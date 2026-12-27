#!/usr/bin/env python3
"""Contrôle structurel d’un SVG selon les conventions du skill svg-creation.

Usage :
    python3 scripts/verify-svg.py [--strict] fichier.svg [fichier.svg ...]

Le script retourne 0 si les fichiers sont conformes, 1 sinon.
Avec --strict, les avertissements provoquent aussi un échec.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
INK_NS = "http://www.inkscape.org/namespaces/inkscape"
INK_GROUPMODE = "{%s}groupmode" % INK_NS
INK_LABEL = "{%s}label" % INK_NS

GRAPHIC_TAGS = frozenset(
    {
        "circle",
        "ellipse",
        "image",
        "line",
        "path",
        "polygon",
        "polyline",
        "rect",
        "text",
        "use",
    }
)

ID_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
URL_REF_RE = re.compile(r"url\(\s*[\x22\x27]?#([^)\s\x22\x27]+)[\x22\x27]?\s*\)")


@dataclass
class Report:
    path: Path
    layers: list[ET.Element] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    object_groups: int = 0
    references: int = 0


def local_name(name: str) -> str:
    return name.rsplit("}", 1)[-1]


def describe(element: ET.Element) -> str:
    tag = local_name(element.tag)
    eid = element.get("id")
    label = element.get(INK_LABEL)
    details = []
    if eid:
        details.append("id=" + repr(eid))
    if label:
        details.append("label=" + repr(label))
    suffix = " (" + ", ".join(details) + ")" if details else ""
    return "<" + tag + ">" + suffix


def valid_viewbox(value: str) -> bool:
    parts = value.replace(",", " ").split()
    if len(parts) != 4:
        return False
    try:
        return all(math.isfinite(float(part)) for part in parts)
    except ValueError:
        return False


def check_file(path: Path) -> Report:
    report = Report(path=path)

    try:
        tree = ET.parse(str(path))
    except (ET.ParseError, OSError) as exc:
        report.errors.append("Lecture/XML impossible : " + str(exc))
        return report

    root = tree.getroot()
    if local_name(root.tag) != "svg":
        report.errors.append("La racine doit être un élément <svg>.")
        return report

    if root.tag != "{%s}svg" % SVG_NS:
        report.errors.append(
            "La racine doit déclarer le namespace SVG http://www.w3.org/2000/svg."
        )

    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raw = ""

    root_start = raw.find("<svg")
    root_end = raw.find(">", root_start) if root_start != -1 else -1
    root_source = (
        raw[root_start : root_end + 1]
        if root_start != -1 and root_end != -1
        else ""
    )
    if root_source and (
        "xmlns:inkscape" not in root_source or INK_NS not in root_source
    ):
        report.warnings.append(
            "xmlns:inkscape absent ou incorrect sur la balise racine."
        )

    for attribute in ("width", "height"):
        if root.get(attribute) is None:
            report.warnings.append(
                "Attribut " + attribute + " absent de la racine."
            )

    view_box = root.get("viewBox")
    if view_box is None:
        report.warnings.append("Attribut viewBox absent de la racine.")
    elif not valid_viewbox(view_box):
        report.errors.append(
            "viewBox invalide : " + repr(view_box) + " (quatre nombres attendus)."
        )

    direct_names = {local_name(child.tag) for child in list(root)}
    if "title" not in direct_names:
        report.warnings.append("Élément <title> absent de la racine.")
    if "desc" not in direct_names:
        report.warnings.append("Élément <desc> absent de la racine.")

    elements = list(root.iter())
    ids: dict[str, ET.Element] = {}
    for element in elements:
        eid = element.get("id")
        if eid is None:
            continue
        if eid in ids:
            report.errors.append("id en double : " + repr(eid) + ".")
        else:
            ids[eid] = element
        if not ID_RE.match(eid):
            report.warnings.append(
                "id non conforme (minuscules ASCII et tirets attendus) : "
                + repr(eid)
                + "."
            )

    layers: list[ET.Element] = []
    for child in list(root):
        child_name = local_name(child.tag)
        if child_name == "g":
            if child.get(INK_GROUPMODE) == "layer":
                layers.append(child)
            else:
                report.errors.append(
                    "Groupe racine non déclaré comme calque : "
                    + describe(child)
                    + "."
                )
        elif child_name in GRAPHIC_TAGS:
            report.errors.append(
                "Forme hors calque directement sous <svg> : "
                + describe(child)
                + "."
            )

    report.layers = layers
    if not layers:
        report.errors.append(
            "Aucun calque : ajouter des groupes <g inkscape:groupmode=layer> "
            "enfants directs de <svg>."
        )

    for layer in layers:
        child_groups = [
            child for child in list(layer) if local_name(child.tag) == "g"
        ]
        naked_graphics = [
            child
            for child in list(layer)
            if local_name(child.tag) in GRAPHIC_TAGS
        ]

        if not child_groups and not naked_graphics:
            report.warnings.append("Calque vide : " + describe(layer) + ".")
        if child_groups and naked_graphics:
            sample = ", ".join(
                describe(child) for child in naked_graphics[:3]
            )
            report.errors.append(
                "Formes non groupées à côté de groupes dans le calque "
                + describe(layer)
                + " : "
                + sample
                + "."
            )
        elif len(naked_graphics) > 1:
            sample = ", ".join(
                describe(child) for child in naked_graphics[:3]
            )
            report.errors.append(
                "Plusieurs formes nues dans le calque "
                + describe(layer)
                + " : "
                + sample
                + " ; les regrouper en objets."
            )

    groups = [
        element for element in elements if local_name(element.tag) == "g"
    ]
    for group in groups:
        if group.get("id") is None:
            report.errors.append("Groupe sans id : " + describe(group) + ".")
        if group.get(INK_LABEL) is None:
            report.errors.append(
                "Groupe sans inkscape:label : " + describe(group) + "."
            )

    layer_identities = {id(layer) for layer in layers}
    report.object_groups = sum(
        1 for group in groups if id(group) not in layer_identities
    )

    reference_count = 0
    for element in elements:
        for attribute_name, value in element.attrib.items():
            if not value:
                continue
            for target in URL_REF_RE.findall(value):
                reference_count += 1
                if target not in ids:
                    report.errors.append(
                        "Référence url(#" + target + ") introuvable sur "
                        + describe(element)
                        + "."
                    )
            if local_name(attribute_name) == "href" and value.startswith("#"):
                reference_count += 1
                target = value[1:]
                if target not in ids:
                    report.errors.append(
                        "Référence href=#" + target + " introuvable sur "
                        + describe(element)
                        + "."
                    )
    report.references = reference_count

    return report


def print_report(report: Report, strict: bool) -> None:
    print()
    print("=== " + str(report.path) + " ===")
    print("Calques : " + str(len(report.layers)))
    for layer in report.layers:
        label = layer.get(INK_LABEL) or "(sans libellé)"
        layer_id = layer.get("id") or "(sans id)"
        print("  - " + label + " [" + layer_id + "]")
    print("Groupes d’objets : " + str(report.object_groups))
    print("Références internes contrôlées : " + str(report.references))

    if report.errors:
        print("Erreurs (" + str(len(report.errors)) + ") :")
        for message in report.errors:
            print("  ERREUR : " + message)
    else:
        print("Erreurs : 0")

    if report.warnings:
        print("Avertissements (" + str(len(report.warnings)) + ") :")
        for message in report.warnings:
            print("  AVERTISSEMENT : " + message)
    else:
        print("Avertissements : 0")

    if report.errors:
        print("Résultat : NON CONFORME.")
    elif report.warnings and strict:
        print("Résultat : NON CONFORME (mode strict, avertissements présents).")
    elif report.warnings:
        print("Résultat : conforme avec avertissements.")
    else:
        print("Résultat : conforme.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Contrôle la structure d’un SVG selon le skill svg-creation."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Faire échouer la validation en présence d’avertissements.",
    )
    parser.add_argument(
        "files",
        nargs="+",
        metavar="fichier.svg",
        help="Fichier(s) SVG à contrôler.",
    )
    args = parser.parse_args(argv)

    exit_code = 0
    for filename in args.files:
        report = check_file(Path(filename))
        print_report(report, args.strict)
        if report.errors or (args.strict and report.warnings):
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
