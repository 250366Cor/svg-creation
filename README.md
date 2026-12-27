# svg-creation

Skill [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH) pour créer des SVG éditables dans Inkscape : calques nommés, objets groupés et déplaçables.

![Modèle fourni par le skill](assets/modele.svg)

## Ce que fait le skill

- impose des calques Inkscape identifiables (`inkscape:groupmode="layer"`, `inkscape:label`, `id`) ;
- regroupe chaque objet déplaçable dans un groupe nommé, avec des sous-groupes pour ses parties ;
- porte les transformations sur les groupes pour qu’un objet se déplace d’un seul geste ;
- refuse les groupes anonymes et les formes nues dans un calque ;
- vérifie les identifiants uniques et les références internes (`url(#…)`, `href="#…"`) ;
- évite de fusionner les formes en un seul `path` ou de rasteriser le dessin ;
- fournit un modèle complet et un validateur structurel (`scripts/verify-svg.py`).

## Contenu

- `SKILL.md` : instructions principales.
- `references/conventions.md` : nommage, transformations, `defs`, clones, texte, reprise d’un SVG existant et anti-exemples.
- `assets/modele.svg` : scène de référence avec 4 calques et 16 groupes d’objets.
- `scripts/verify-svg.py` : validateur structurel Python, sans dépendance.

## Prérequis

- DeepSeek Harness.
- Python 3.9 ou plus récent pour le validateur (bibliothèque standard uniquement).
- Inkscape est recommandé pour l’édition visuelle ; il n’est pas nécessaire pour générer ou valider le SVG.

## Installation

### Globale (tous les workspaces)

```sh
git clone https://github.com/250366Cor/svg-creation.git "$HOME/.dsh/skills/svg-creation"
```

### Projet

Depuis la racine du workspace :

```sh
mkdir -p .dsh/skills
git clone https://github.com/250366Cor/svg-creation.git .dsh/skills/svg-creation
```

### Mise à jour

```sh
git -C "$HOME/.dsh/skills/svg-creation" pull
```

Le dossier projet (`.dsh/skills`) est prioritaire sur le dossier global (`~/.dsh/skills`) quand les deux contiennent un skill de même nom.

## Utilisation

Demandez simplement un SVG en langage naturel. Le skill est sélectionné automatiquement grâce à sa description ; il n’est pas nécessaire de le nommer.

```text
/svg-creation
```

Cette forme explicite sert à forcer le chargement. Dans une session DSH déjà ouverte, rechargez la page du GUI ou ouvrez une nouvelle conversation après l’ajout ou la modification d’un `SKILL.md` : le menu `/` met sa liste en cache par conversation.

## Validation

```sh
python3 "$HOME/.dsh/skills/svg-creation/scripts/verify-svg.py" --strict fichier.svg
```

Le script contrôle le XML, les calques, les groupes nommés, les identifiants uniques, les références internes et les formes non groupées. Il renvoie `0` si le SVG est conforme. Sans `--strict`, les avertissements sont signalés sans faire échouer la validation ; en mode strict, ils échouent aussi.

Le modèle fourni passe avec 4 calques, 16 groupes d’objets, 0 erreur et 0 avertissement.

## Sources

- [SVG : l’élément `g` — MDN](https://developer.mozilla.org/fr/docs/Web/SVG/Element/g)
- [SVG : attribut `transform` — MDN](https://developer.mozilla.org/fr/docs/Web/SVG/Attribute/transform)
- [Inkscape](https://inkscape.org/) — logiciel cible pour les calques et l’édition.

## Licence

Distribué sous licence [MIT](LICENSE).
