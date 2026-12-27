# Conventions de structuration SVG

Ce document détaille les choix de structure du skill. Les règles minimales sont dans `SKILL.md` ; le script de validation automatise une partie des contrôles.

## Hiérarchie attendue

```xml
<svg ...>
  <title>...</title>
  <desc>...</desc>
  <defs>...</defs>
  <g id="calque-fond" inkscape:groupmode="layer" inkscape:label="Fond">
    <g id="fond-ciel" inkscape:label="Ciel">...</g>
    <g id="fond-sol" inkscape:label="Sol">...</g>
  </g>
  <g id="calque-sujet" inkscape:groupmode="layer" inkscape:label="Sujet">
    <g id="sujet-maison" inkscape:label="Maison" transform="translate(250 280)">
      <g id="maison-toit" inkscape:label="Toit">...</g>
      <g id="maison-corps" inkscape:label="Corps">...</g>
      <g id="maison-porte" inkscape:label="Porte" transform="translate(88 78)">...</g>
    </g>
  </g>
</svg>
```

- **Calque** : groupe de premier niveau, visible comme calque dans Inkscape (`inkscape:groupmode="layer"`), nommé par `inkscape:label`.
- **Objet** : groupe nommé qui correspond à ce que l’utilisateur veut déplacer d’un bloc.
- **Sous-objet** : groupe nommé à l’intérieur d’un objet.
- **Forme** : `path`, `rect`, `circle`, `text`, etc. Elle n’a pas besoin de label mais doit rester dans un objet.

### Choisir les calques

Un calque regroupe des objets de même rôle. Pour une illustration, on peut partir de `Fond`, `Décor`, `Sujet`, `Annotations`. Pour un schéma : `Cadre`, `Éléments`, `Connecteurs`, `Légendes`. Adapter aux besoins ; ne pas créer un calque par forme ou par couleur. Si toute la composition n’est qu’un seul objet, un seul calque suffit, mais l’objet à l’intérieur doit être nommé.

### Choisir le niveau de groupement

Grouper ce qui bouge ensemble :

- une fenêtre = cadre + vitrage + croisillons, dans un seul groupe ;
- plusieurs fenêtres = des sous-groupes distincts si on veut les déplacer séparément, ou un seul groupe `maison-fenetres` si elles bougent toujours ensemble ;
- un personnage = groupe racine, avec sous-groupes tête, buste, bras, jambes ; les parties doivent rester cohérentes par rapport à leur groupe parent.

Éviter de tout grouper dans un grand groupe unique : les objets ne seraient plus déplaçables indépendamment. Éviter aussi un groupe par primitive sans signification.

## Transformations

- Dessiner chaque objet dans ses coordonnées locales, puis placer son groupe avec `transform="translate(x y)"`.
- Utiliser `transform` sur les groupes plutôt que sur les formes. Pour une rotation, préférer `rotate(angle cx cy)` avec un centre explicite, ou régler le centre par translation.
- Pour une illustration figée, `translate`, `rotate` et `scale` suffisent. Réserver `matrix` aux cas où il est indispensable.
- Les transformations se composent dans l’ordre écrit. Documenter les cas non évidents dans un commentaire XML ou dans le nom du groupe.
- Un groupe avec `transform` peut contenir d’autres groupes transformés : c’est normal pour des sous-objets. Ne pas multiplier les transformations équivalentes sur les formes enfants.

## defs, liens et clones

- Placer les définitions avant les calques.
- Un dégradé se référence par `fill="url(#degrade-ciel)"`. Les filtres et clipPaths utilisent des références similaires.
- Utiliser `xlink:href` pour `<use>` et `<image>` et déclarer `xmlns:xlink="http://www.w3.org/1999/xlink"` sur la racine.
- Si un objet réutilisé doit être déplacé séparément, chaque `<use>` est dans un groupe avec son propre id et label. Le nom du groupe décrit l’instance (« Arbre gauche »), pas la définition.
- Ne pas renommer un id sans corriger toutes ses références.
- Éviter les `id` générés par les outils (`linearGradient1234`) dans le document final : les renommer de façon sémantique et stable.

## Texte

- Garder `<text>` modifiable, sauf demande de vectorisation. Un bloc de texte (titre + sous-titre) peut être un seul objet nommé, avec ses lignes en `<text>` séparés ou en `<tspan>`.
- Utiliser des polices avec fallback (`font-family="DejaVu Sans, sans-serif"`) ou les polices fournies par la demande. Ne pas dépendre d’une police non disponible sans le signaler.
- Échapper les caractères XML (`&` → `&amp;`, `<` → `&lt;`).
- Placer les textes dans un calque dédié s’ils peuvent être déplacés ou masqués séparément ; dans un objet existant s’ils font partie de l’objet (étiquette d’un bouton, par exemple).

## Reprendre ou modifier un SVG existant

1. Lire le fichier avant modification. Conserver l’organisation, les `id` référencés, les commentaires utiles.
2. Identifier les groupes de premier niveau et les renommer si nécessaire. Ajouter `inkscape:groupmode="layer"` et `inkscape:label` aux calques ; ne pas transformer en calque chaque groupe interne.
3. Regrouper les formes qui appartiennent manifestement au même objet. Ne pas déplacer arbitrairement un élément d’un groupe à l’autre.
4. Ne pas renommer un id référencé. Ne pas supprimer un élément juste pour simplifier si son contenu est utilisé.
5. Si le fichier est un SVG exporté et aplati (un grand path, peu ou pas de groupes), ne pas inventer une structure artificielle : le signaler, créer au minimum les calques demandés, et proposer une reconstruction si c’est acceptable.
6. Valider après modification. Lorsqu’un fichier legacy ne peut pas être rendu conforme sans changement de rendu, utiliser le script sans `--strict` et lister les avertissements restants.

## Contrôles manuels (en plus du script)

- Le nom des calques et des groupes correspond encore à leur contenu.
- Les éléments ne débordent pas de la page (sauf filtre ou ombre voulus) et les textes ne sont pas tronqués.
- Les parties d’un objet sont bien dans son groupe, pas éparpillées dans le calque.
- Les groupes vides ou inutilisés ont été supprimés.
- Le rendu ouvert dans Inkscape correspond à l’intention.

## Anti-exemples

```xml
<!-- Mauvais : formes nues, groupes anonymes, tout aplati -->
<svg ...>
  <path id="path1" d="..."/>
  <g transform="translate(20 40)">
    <rect .../>
    <rect .../>
  </g>
</svg>
```

```xml
<!-- Bon : calque nommé, objet groupé et déplaçable -->
<svg ...>
  <g id="calque-sujet" inkscape:groupmode="layer" inkscape:label="Sujet">
    <g id="sujet-cartouche" inkscape:label="Cartouche" transform="translate(20 40)">
      <g id="cartouche-fond" inkscape:label="Fond du cartouche">
        <rect id="cartouche-rect" width="220" height="80" rx="12" fill="#e3f2fd"/>
      </g>
      <g id="cartouche-texte" inkscape:label="Texte du cartouche">
        <text id="cartouche-titre" x="16" y="32" font-size="18">Titre</text>
      </g>
    </g>
  </g>
</svg>
```
