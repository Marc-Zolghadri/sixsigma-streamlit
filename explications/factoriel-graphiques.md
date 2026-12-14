# Concepts de base

## À quoi sert cet outil ?

Cette page **visualise** le modèle obtenu sur la page **2. Analyser**, et cherche le **meilleur réglage**. Elle sert à comprendre les effets d'un coup d'œil et à choisir les valeurs des facteurs.

## Les graphiques de la page

| Onglet | Ce qu'il montre | Comment le lire |
|---|---|---|
| **Effets principaux** | La réponse moyenne aux niveaux bas et haut de chaque facteur. | Une ligne très pentue = un facteur influent. Une ligne plate = peu d'effet. |
| **Interactions** | Pour chaque paire de facteurs, une ligne par niveau du second facteur. | Lignes **parallèles** = pas d'interaction. Lignes qui **convergent ou se croisent** = interaction. |
| **Cube** | La réponse prédite aux 8 coins d'un cube (3 facteurs). | Repérez le coin le plus favorable. |
| **Surface de réponse** | La réponse prédite en fonction de deux facteurs, les autres étant fixés. | Courbes d'isoréponse (comme une carte de randonnée) ou surface 3D. |
| **Prédiction** | La réponse prédite pour un réglage que vous choisissez. | |

## Un exemple simple : lire une interaction

Rugosité Ra selon la vitesse, pour deux avances :

- À **avance faible** : Ra passe de 0,56 à 0,38 µm quand la vitesse augmente (−0,18).
- À **avance forte** : Ra passe de 0,79 à 0,75 µm (−0,04).

Les deux lignes ne sont pas parallèles : il y a une **interaction**. Augmenter la vitesse n'est utile **que** si l'avance est faible.

## Chercher le meilleur réglage

1. Choisissez l'objectif : **maximiser**, **minimiser** ou **atteindre une cible**.
2. La page cherche le réglage qui donne la meilleure réponse prédite, **à l'intérieur du domaine testé**.
3. Pour les facteurs qualitatifs, elle teste chaque modalité.

Le réglage proposé est une **prédiction**. Il faut le **confirmer** par quelques essais réels.

## Comment utiliser la page

1. Vérifiez que le modèle de la page **2. Analyser** est à jour (il est réutilisé ici).
2. Parcourez les onglets de graphiques.
3. Dans **Surface de réponse**, choisissez les deux axes et réglez les autres facteurs avec les curseurs.
4. Dans **Recherche du meilleur réglage**, choisissez l'objectif, puis lisez le réglage et la réponse prédite.

## Erreurs fréquentes

- Choisir un réglage **hors** du domaine testé : le modèle n'y est pas valable.
- Oublier les autres réponses : un réglage qui minimise la rugosité peut réduire la productivité.
- Ne pas faire d'essais de confirmation.

## Pour résumer

- Les graphiques montrent la force des effets et les interactions.
- L'optimisation propose un réglage dans le domaine testé.
- Confirmez toujours le réglage par des essais réels.

# Pour aller plus loin

## 1. Graphiques d'effets

Le graphique des effets principaux trace les moyennes marginales $\bar y_{j-}$ et $\bar y_{j+}$ ; dans un plan orthogonal équilibré, leur différence est exactement l'effet estimé. Le graphique d'interaction $A\times B$ trace les quatre moyennes de cellule $\bar y_{A\pm B\pm}$ ; l'interaction vaut la moitié de la différence des pentes.

## 2. Surface de réponse d'un modèle du premier ordre avec interactions

Pour $\hat y = b_0 + b_1x_1 + b_2x_2 + b_{12}x_1x_2$, la surface est un **paraboloïde hyperbolique** (une « selle » tordue), et non un plan : les courbes d'isoréponse sont des hyperboles. Sans interaction, ce sont des droites parallèles. Un modèle avec seulement des termes linéaires et d'interaction ne peut **pas** avoir d'optimum intérieur : l'optimum est toujours sur le bord du domaine.

## 3. Optimisation

La page cherche le réglage par une grille sur le domaine codé $[-1;1]^k$ (et l'ensemble des modalités qualitatives). Pour plusieurs réponses, on utilise des **fonctions de désirabilité** (Derringer et Suich, 1980) : chaque réponse est transformée en une désirabilité $d_i \in [0,1]$, et l'on maximise la moyenne géométrique $D = (\prod d_i)^{1/m}$.

## 4. Au-delà du domaine : méthode de la plus forte pente

Si l'optimum est sur un bord, on peut se déplacer dans la direction du gradient $\nabla\hat y = (b_1, b_2, \dots)$ (méthode de la **plus forte pente**, Box et Wilson, 1951), faire des essais le long de ce chemin, puis construire un nouveau plan autour du meilleur point. Près d'un optimum, un plan **composite centré** permet d'ajuster un modèle du second ordre :

$$\hat y = b_0 + \sum b_jx_j + \sum b_{jj}x_j^2 + \sum_{j<l}b_{jl}x_jx_l,$$

dont on étudie le point stationnaire par analyse canonique.

## 5. Incertitude de prédiction

La variance d'une prédiction au point $x_0$ vaut $\sigma^2\,x_0^\top(X^\top X)^{-1}x_0 = \sigma^2 p/N$ au centre pour un plan orthogonal à $p$ termes ; elle augmente aux bords et explose hors du domaine. C'est pourquoi l'optimisation est limitée au domaine expérimental.

## Références

- G. E. P. Box, K. B. Wilson, « On the experimental attainment of optimum conditions », *JRSS B*, 13 (1951).
- G. Derringer, R. Suich, « Simultaneous optimization of several response variables », *J. of Quality Technology*, 12 (1980).
- R. H. Myers, D. C. Montgomery, C. M. Anderson-Cook, *Response Surface Methodology*, Wiley.
