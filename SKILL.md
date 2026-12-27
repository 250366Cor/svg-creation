---
name: svg-creation
description: À utiliser dès qu’une tâche crée, dessine, modifie ou restructure un fichier SVG (illustration, icône, schéma, logo, plan, motif), en particulier pour Inkscape. Produit des calques nommés et des objets groupés, identifiables et déplaçables.
---

# Créer des SVG éditables dans Inkscape

Objectif : livrer un SVG lisible dans le panneau « Calques et objets » d’Inkscape, où chaque calque et chaque objet porte un nom, et où chaque objet se déplace en un seul geste. Ne pas aplatir ni fusionner la structure.

## Règles impératives

### Calques

- Les calques sont des `<g>` enfants directs de `<svg>`, avec `inkscape:groupmode="layer"`, `inkscape:label="Nom lisible"` et un `id` unique.
- Déclarer `xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"` sur la racine.
- Un calque correspond à une intention ou une zone (fond, décor, sujet, annotations…), pas à une couleur ni à une forme. L’ordre des calques et des objets est l’ordre d’empilement, du bas vers le haut.
- Aucun `<g>` racine sans `groupmode="layer"` ; aucune forme graphique directement sous `<svg>`.

### Objets

- Chaque objet logique est un `<g id="..." inkscape:label="...">` placé dans un calque. Ses formes sont dans ce groupe.
- Grouper à l’unité déplaçable la plus petite : les parties qui doivent bouger ensemble dans un même groupe, celles qui bougent indépendamment dans des sous-groupes nommés.
- Porter les transformations sur le groupe (`transform="translate(...)"`), pas sur chaque forme. C’est le groupe que l’utilisateur déplace.
- Un calque ne contient pas de formes nues : il contient des groupes d’objets. Exception : s’il ne contient qu’un seul objet, le calque sert lui-même de groupe (pas de double groupe inutile).
- Tout `<g>` a un `id` et un `inkscape:label`. Aucun groupe anonyme.

### Nommage et références

- `id` : ASCII, minuscules, kebab-case, sémantique (`calque-decor`, `decor-soleil`, `decor-soleil-disque`), unique dans le document. Jamais `path1` ni `g2`. Préserver les `id` existants lors d’une modification.
- `inkscape:label` : libellé lisible dans la langue de l’utilisateur (`Soleil`, `Roue avant`).
- Dégradés, filtres, masques, clipPaths et symboles dans `<defs>`, avec des ids préfixés (`degrade-`, `filtre-`, `clip-`, `symbole-`). Toute référence interne (`url(#id)`, `href="#id"`) doit résoudre.
- Pour `<use>` et `<image>`, employer `xlink:href` et déclarer `xmlns:xlink` s’il est utilisé ; envelopper chaque instance déplaçable dans un groupe nommé.

### SVG valide et pérenne

- Racine complète : `xmlns`, `xmlns:inkscape`, `width`, `height`, `viewBox`, `version="1.1"`. Ajouter `<title>` et `<desc>`.
- Textes en `<text>` modifiables, sauf demande contraire de vectorisation. Éviter scripts, ressources externes, `foreignObject` et base64 non demandés.
- Ne pas fusionner les formes en un seul `<path>` ; ne pas rasteriser.

## Démarche

1. **Cadrer** : dimensions, `viewBox`, fond opaque ou transparent, chemin de sortie. Esquisser la liste des calques et des objets.
2. **Construire** : `defs` d’abord, puis calques du bas vers le haut ; créer et nommer les groupes au fur et à mesure. `assets/modele.svg` donne un exemple complet ; ne pas le livrer tel quel.
3. **Vérifier** : lancer la validation ci-dessous et corriger erreurs et avertissements. Si un moteur de rendu est disponible (Inkscape en CLI, `rsvg-convert`, navigateur, `cairosvg`), exporter un PNG et l’inspecter visuellement, puis corriger débordements, chevauchements et contraste. Sinon, contrôler les coordonnées par rapport au `viewBox`.
4. **Livrer** : indiquer le chemin du fichier et un résumé bref des calques et objets. Ne pas aplatir.

## Validation

Depuis le dossier du skill (base indiquée par l’outil de chargement du skill) :

```bash
python3 scripts/verify-svg.py --strict chemin/vers/fichier.svg
```

Le script contrôle le XML, les calques, les groupes nommés, les ids uniques, les références internes et les formes non groupées. `--strict` échoue aussi sur les avertissements (nommage, `<title>`/`<desc>`, `viewBox` manquants). Pour un SVG existant qu’on ne peut pas restructurer entièrement, lancer sans `--strict` et signaler les écarts restants. Vérifier aussi le rendu dans Inkscape quand c’est possible.

## Compléments

- `references/conventions.md` : hiérarchie, transformations, `<use>`, texte, reprise d’un SVG existant, anti-exemples.
- `assets/modele.svg` : scène de référence avec calques et groupes.
- `scripts/verify-svg.py` : contrôle automatique.
