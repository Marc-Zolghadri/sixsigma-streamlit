# Concepts de base

## À quoi sert cet outil ?

Cet outil **résume** une série de mesures par quelques nombres et quelques graphiques. Il répond à trois questions :

1. **Où sont les valeurs ?** C'est la **position** (moyenne, médiane).
2. **Combien varient-elles ?** C'est la **dispersion** (écart-type, étendue).
3. **Quelle forme a la distribution ?** Symétrique, asymétrique, avec des valeurs isolées ?

C'est la première étape de toute analyse. Regardez toujours vos données avant de faire un test.

## Les indicateurs de position

| Indicateur | Définition | Remarque |
|---|---|---|
| **Moyenne** | Somme des valeurs divisée par leur nombre. | Sensible aux valeurs extrêmes. |
| **Médiane** | Valeur du milieu : 50 % des valeurs sont en dessous. | Robuste : une valeur extrême la change peu. |
| **Quartile Q1 / Q3** | 25 % / 75 % des valeurs sont en dessous. | Délimitent la moitié centrale des données. |
| **Minimum / maximum** | Plus petite / plus grande valeur. | |

## Les indicateurs de dispersion

| Indicateur | Définition |
|---|---|
| **Étendue** | Maximum moins minimum. |
| **Écart-type s** | Écart « typique » entre une valeur et la moyenne. Il a la même unité que les données. |
| **Variance** | Écart-type au carré. |
| **Écart interquartile (IQR)** | Q3 moins Q1 : largeur de la moitié centrale des données. |
| **Coefficient de variation** | Écart-type divisé par la moyenne : dispersion relative, en %. |

## Les indicateurs de forme

- **Asymétrie** : proche de 0 pour une distribution symétrique ; positive si une longue queue part vers la droite (temps de réparation, rugosité).
- **Aplatissement** : proche de 0 pour une loi normale (aplatissement « en excès ») ; positif si la distribution a plus de valeurs extrêmes qu'une loi normale.

## Un exemple simple

Délais de livraison de 8 commandes, en jours : 12, 15, 11, 14, **30**, 13, 12, 16.

- Moyenne = 15,4 jours. Médiane = 13,5 jours. Écart-type = 6,1 jours.
- Sans la valeur 30 : moyenne = 13,3, médiane = 13, écart-type = 1,8.

La valeur 30 change beaucoup la moyenne et l'écart-type, mais peu la médiane. Avant de la supprimer, cherchez sa cause : c'est peut-être une information importante.

## Les graphiques de la page

| Graphique | Ce qu'il montre |
|---|---|
| **Histogramme** | La forme de la distribution : symétrie, pics, valeurs isolées. |
| **Boîtes à moustaches** | Médiane, quartiles et valeurs atypiques ; idéal pour comparer des groupes. |
| **Diagramme à points** | Chaque valeur individuellement ; utile avec peu de données. |
| **Série chronologique** | Les valeurs dans l'ordre de la colonne : tendance, dérive, saut. |

## Comment utiliser la page

1. Choisissez les données (jeu du cours, fichier ou tableau collé).
2. Choisissez la variable à décrire.
3. Si vous voulez comparer des groupes, choisissez une colonne de groupe (machine, équipe, fournisseur).
4. Lisez le tableau des indicateurs, puis parcourez les quatre graphiques.

## Erreurs fréquentes

- Ne regarder que la moyenne. Deux procédés de même moyenne peuvent avoir des dispersions très différentes.
- Supprimer une valeur extrême sans chercher sa cause.
- Ignorer l'ordre des données : une dérive dans le temps est invisible sur un histogramme.
- Décrire ensemble des données qui viennent de deux machines différentes : on obtient parfois un histogramme à deux bosses.

## Pour résumer

- Décrivez la position, la dispersion et la forme.
- La médiane et l'IQR résistent aux valeurs extrêmes.
- Regardez toujours les graphiques, et pas seulement les nombres.

# Pour aller plus loin

## 1. Définitions

Pour un échantillon $x_1,\dots,x_n$ :

$$\bar x = \frac1n\sum x_i, \qquad s^2 = \frac{1}{n-1}\sum (x_i-\bar x)^2, \qquad s = \sqrt{s^2}.$$

Le dénominateur $n-1$ (correction de Bessel) rend $s^2$ sans biais : $E[S^2] = \sigma^2$. On « perd » un degré de liberté car les écarts $x_i - \bar x$ ont une somme nulle. Note : $s$ reste légèrement biaisé, $E[S] = c_4\sigma$.

**Erreur type de la moyenne** : $s/\sqrt n$. Elle mesure la précision de $\bar x$, et non la dispersion des données.

## 2. Forme

Coefficients d'asymétrie et d'aplatissement (en excès) :

$$g_1 = \frac{\frac1n\sum(x_i-\bar x)^3}{\left(\frac1n\sum(x_i-\bar x)^2\right)^{3/2}}, \qquad g_2 = \frac{\frac1n\sum(x_i-\bar x)^4}{\left(\frac1n\sum(x_i-\bar x)^2\right)^{2}} - 3.$$

Pour une loi normale, $g_1$ et $g_2$ valent 0 en théorie. Leurs fluctuations d'échantillonnage sont grandes : l'écart-type de $g_1$ vaut environ $\sqrt{6/n}$, celui de $g_2$ environ $\sqrt{24/n}$. Avec $n = 30$, une asymétrie de 0,5 n'est pas anormale.

## 3. Quantiles et boîtes à moustaches

Il existe plusieurs définitions des quantiles empiriques (Hyndman et Fan en recensent neuf). La page utilise l'interpolation linéaire de NumPy (type 7), comme Excel et R par défaut. Les logiciels peuvent donc différer légèrement pour Q1 et Q3.

Dans la boîte à moustaches de Tukey, une valeur est **atypique** si elle est hors de $[Q_1 - 1{,}5\,\mathrm{IQR} ;\ Q_3 + 1{,}5\,\mathrm{IQR}]$. Pour une loi normale, cela concerne environ 0,7 % des valeurs : une valeur signalée n'est donc pas forcément une erreur.

## 4. Estimateurs robustes

- **Médiane** : point de rupture de 50 % (la moitié des données peut être corrompue avant qu'elle ne parte à l'infini). La moyenne a un point de rupture nul.
- **MAD** (écart absolu médian) : $\mathrm{MAD} = \operatorname{médiane}|x_i - \operatorname{médiane}(x)|$ ; $1{,}4826 \times \mathrm{MAD}$ estime $\sigma$ pour une loi normale.
- **IQR** : $\mathrm{IQR}/1{,}349$ estime aussi $\sigma$ pour une loi normale.

## 5. Données ordonnées dans le temps

L'écart-type global $s$ mélange la variation à court terme et la variation entre périodes. La différence entre $s$ et $\overline{MR}/1{,}128$ (écart-type à court terme) révèle une instabilité. C'est la base des indices $C_p$ et $P_p$ (voir **Capabilité**) et des cartes de contrôle.

## Références

- J. W. Tukey, *Exploratory Data Analysis*, Addison-Wesley, 1977.
- R. J. Hyndman, Y. Fan, « Sample quantiles in statistical packages », *The American Statistician*, 50 (1996).
- P. J. Huber, E. M. Ronchetti, *Robust Statistics*, Wiley.
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, chapitre 1 « Exploratory Data Analysis ».
