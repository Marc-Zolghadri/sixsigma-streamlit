# Concepts de base

## À quoi sert cet outil ?

Cette page **prépare** un plan factoriel complet 2ᵏ : la liste des essais à réaliser, dans quel ordre, et une feuille pour saisir les résultats. C'est la première des trois pages (Construire → Analyser → Graphiques).

## Qu'est-ce qu'un plan factoriel complet 2ᵏ ?

- **k** est le nombre de facteurs.
- Chaque facteur a **2 niveaux** : un niveau bas (codé −1) et un niveau haut (codé +1).
- Le plan teste **toutes les combinaisons** : 2 × 2 × … × 2 = 2ᵏ essais.

| Nombre de facteurs k | Nombre d'essais 2ᵏ |
|---|---|
| 2 | 4 |
| 3 | 8 |
| 4 | 16 |
| 5 | 32 |

## Exemple : plan 2³

Trois facteurs : Vitesse (180 / 240), Avance (0,08 / 0,15), Lubrification (Sec / Émulsion).

| Essai | Vitesse | Avance | Lubrification |
|---|---|---|---|
| 1 | − | − | − |
| 2 | + | − | − |
| 3 | − | + | − |
| 4 | + | + | − |
| 5 | − | − | + |
| 6 | + | − | + |
| 7 | − | + | + |
| 8 | + | + | + |

Chaque colonne contient autant de « − » que de « + ». Les colonnes sont **orthogonales** : on peut estimer l'effet de chaque facteur sans qu'il soit mélangé avec les autres.

## Les options de la page

| Option | Rôle | Conseil |
|---|---|---|
| **Nombre de facteurs** | De 2 à 7. | Commencez par les facteurs jugés les plus influents. |
| **Nature** | Quantitatif (une valeur numérique) ou qualitatif (deux catégories). | |
| **Niveaux bas / haut** | Les deux valeurs testées. | Assez écartées pour voir un effet, mais dans le domaine sûr du procédé. |
| **Réponses** | Les grandeurs mesurées à chaque essai. | On peut en suivre plusieurs. |
| **Répétitions** | Nombre de fois que le plan complet est refait. | Au moins 2 pour estimer le bruit, si le budget le permet. |
| **Points centraux** | Essais au milieu de tous les facteurs quantitatifs. | 3 à 5 : ils mesurent le bruit et détectent une courbure. |
| **Randomiser** | Tire l'ordre des essais au hasard. | Toujours, sauf contrainte forte. |
| **Une répétition = un bloc** | Chaque répétition forme un bloc (un jour, un lot). | Utile si les répétitions sont faites à des moments différents. |
| **Graine** | Rend le tirage au hasard reproductible. | |

## Comment utiliser la page

1. Indiquez le nombre de facteurs, puis pour chacun : nom, nature, niveaux.
2. Indiquez la ou les réponses.
3. Choisissez les répétitions, les points centraux, la randomisation et les blocs.
4. Cliquez sur **Générer le plan** (ou chargez l'exemple du laminage). Le plan apparaît dans l'ordre des essais à réaliser ; vous pouvez le télécharger en CSV ou en Excel.
5. Réalisez les essais **dans cet ordre**, puis saisissez les résultats dans l'onglet **Saisie des résultats**.
6. Consultez la matrice codée, la matrice des signes et la visualisation (cube) si vous le souhaitez.
7. Quand tous les résultats sont saisis, passez à la page **2. Analyser**.

## Erreurs fréquentes

- Choisir des niveaux trop proches : l'effet est noyé dans le bruit.
- Choisir des niveaux dangereux ou impossibles à régler.
- Faire les essais dans l'ordre du tableau (non randomisé) : une dérive peut être prise pour un effet.
- Ne pas noter les incidents pendant les essais.

## Pour résumer

- Un plan 2ᵏ teste toutes les combinaisons de 2 niveaux de k facteurs.
- Répétitions et points centraux mesurent le bruit.
- La randomisation protège contre les dérives.

# Pour aller plus loin

## 1. Codage des facteurs

Un facteur quantitatif de niveaux $b$ (bas) et $h$ (haut) est codé

$$x = \frac{X - (h+b)/2}{(h-b)/2} \in \{-1;\,+1\}.$$

Un facteur qualitatif reçoit arbitrairement −1 et +1 pour ses deux modalités. Le codage rend les coefficients comparables entre eux, quelles que soient les unités.

## 2. Orthogonalité

La matrice du modèle $X$ (colonnes : constante, effets principaux, produits deux à deux…) d'un plan $2^k$ complet vérifie $X^\top X = N\,I$. Conséquences :

- les coefficients sont estimés **indépendamment** : $\hat\beta = X^\top y/N$ ;
- retirer un terme ne change pas les autres coefficients ;
- tous les coefficients ont la même variance $\sigma^2/N$.

## 3. Points centraux

Placés en $x = 0$ pour tous les facteurs quantitatifs, $n_c$ points centraux :

- estiment l'erreur pure sans modifier l'orthogonalité des effets ;
- permettent de tester la **courbure** en comparant la moyenne des points centraux à celle des points du plan : $SC_{courbure} = \frac{N n_c(\bar y_F - \bar y_C)^2}{N + n_c}$, à 1 degré de liberté.

Un plan à 2 niveaux ne peut pas dire **quel** facteur courbe : il faut alors un plan composite centré (surface de réponse). Avec des facteurs qualitatifs, les points centraux sont répétés pour chaque combinaison des modalités qualitatives.

## 4. Blocs

Si les essais ne peuvent pas être faits dans des conditions homogènes (plusieurs jours, plusieurs lots), on les répartit en blocs. Avec « une répétition = un bloc », l'effet du bloc est estimé séparément et retiré de l'erreur. Pour un plan non répété, on peut aussi confondre volontairement le bloc avec l'interaction d'ordre le plus élevé (générateur $B = ABC$).

## 5. Nombre de répétitions et puissance

Avec $r$ répétitions d'un plan $2^k$ ($N = r\,2^k$ essais), l'écart-type d'un effet vaut $2\sigma/\sqrt N$. Pour détecter un effet $\Delta$ avec une puissance $1-\beta$ au niveau α, il faut approximativement

$$N \ge \frac{4\,(t_{1-\alpha/2} + t_{1-\beta})^2\,\sigma^2}{\Delta^2}.$$

## 6. Au-delà du factoriel complet

Quand $k$ grandit, $2^k$ devient trop grand. Les **plans fractionnaires** $2^{k-p}$ n'étudient qu'une fraction des combinaisons, au prix d'**alias** (effets confondus), choisis selon la **résolution** du plan (III, IV, V). Les plans de **Plackett-Burman** criblent beaucoup de facteurs en peu d'essais.

## Références

- G. E. P. Box, J. S. Hunter, W. G. Hunter, *Statistics for Experimenters*, Wiley (chapitres 5 et 6).
- D. C. Montgomery, *Design and Analysis of Experiments*, Wiley (chapitres 6 et 7).
- J. Goupy, *Les plans d'expériences*, Dunod.
