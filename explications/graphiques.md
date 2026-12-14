# Concepts de base

## À quoi sert cet outil ?

Cet outil trace les trois graphiques les plus utiles pour **regarder des données** avant de les analyser :

| Graphique | Il montre… | Question typique |
|---|---|---|
| **Histogramme** | la forme d'une distribution | Les valeurs sont-elles symétriques ? Y a-t-il deux populations ? |
| **Boîtes à moustaches** | la position et la dispersion de plusieurs groupes | Les machines ont-elles la même médiane et la même dispersion ? |
| **Nuage de points** | la relation entre deux variables | Le diamètre augmente-t-il avec l'usure de l'outil ? |

Vous pouvez utiliser un jeu du cours, importer un fichier (CSV ou Excel) ou **coller un tableau** copié depuis Excel.

## L'histogramme

- L'axe horizontal est découpé en **classes** (intervalles de même largeur).
- La hauteur de chaque barre est le nombre de valeurs dans la classe.
- Vous pouvez ajouter la courbe normale, la moyenne et les limites de spécification (LSI, LSS).
- Vous pouvez colorer les barres par groupe.

**Ce qu'il faut chercher :**

| Forme | Interprétation possible |
|---|---|
| Une cloche symétrique | Variation naturelle, souvent proche de la loi normale. |
| Une longue queue à droite | Grandeur bornée à 0 (temps, rugosité) : loi asymétrique. |
| Deux bosses | Deux populations mélangées (deux machines, deux fournisseurs) : séparez les groupes. |
| Une barre isolée loin des autres | Valeur atypique : erreur de saisie ou cause spéciale. |
| Une coupure nette près d'une limite | Tri ou retouche des pièces hors tolérance. |

## La boîte à moustaches

- La **boîte** va du 1er quartile (Q1) au 3e quartile (Q3) : elle contient la moitié centrale des valeurs.
- Le **trait** dans la boîte est la **médiane**.
- Les **moustaches** vont jusqu'aux valeurs les plus éloignées qui restent à moins de 1,5 fois la hauteur de la boîte.
- Les **points isolés** au-delà sont des valeurs atypiques.

Comparez les groupes : position des médianes, hauteur des boîtes (dispersion), symétrie, valeurs atypiques.

## Le nuage de points

- Chaque point est une observation : X en abscisse, Y en ordonnée.
- La **droite (ou courbe) d'ajustement** résume la tendance. Vous pouvez choisir un degré 1 (droite), 2 ou 3.
- Les **bandes** montrent l'incertitude : la bande de confiance concerne la **courbe moyenne** ; la bande de prédiction concerne une **nouvelle observation**.
- **R²** indique la part de la variation de Y expliquée par X.

## Un exemple simple

On trace le diamètre en fonction du nombre de pièces usinées depuis le changement de plaquette.

- Le nuage monte de façon régulière : l'outil s'use et le diamètre grossit.
- La droite a une pente de 0,00012 mm par pièce et R² = 98 %.
- Conclusion : l'usure explique presque toute la variation. On peut prévoir quand changer la plaquette.

## Comment utiliser la page

1. Choisissez la source des données. Pour coller un tableau : la première ligne contient les noms de colonnes ; la virgule décimale est acceptée.
2. Corrigez si besoin les données dans le tableau éditable.
3. Choisissez l'onglet du graphique et les colonnes.
4. Réglez les options (classes, groupes, limites, degré, bandes…).
5. Téléchargez le graphique en image (icône appareil photo dans la barre du graphique).

## Erreurs fréquentes

- Conclure sur la forme d'un histogramme fait avec 15 valeurs.
- Choisir trop peu ou trop de classes : la forme change.
- Confondre corrélation et causalité dans un nuage de points.
- Prolonger une courbe de tendance en dehors des valeurs observées.

## Pour résumer

- Regardez toujours les données avant de calculer.
- Histogramme pour la forme, boîtes pour comparer, nuage pour les relations.

# Pour aller plus loin

## 1. Histogramme comme estimateur de densité

Avec des classes de largeur $h$, l'histogramme normalisé $\hat f(x) = \frac{n_j}{nh}$ estime la densité. Son erreur quadratique intégrée est minimale pour $h \propto n^{-1/3}$ :

- règle de **Scott** : $h = 3{,}49\,s\,n^{-1/3}$ (optimale pour une loi normale) ;
- règle de **Freedman-Diaconis** : $h = 2\,\mathrm{IQR}\,n^{-1/3}$ (robuste) ;
- règle de **Sturges** : $k = 1+\log_2 n$ classes (souvent trop peu pour $n$ grand).

L'estimation par **noyau** $\hat f(x) = \frac{1}{nh}\sum K\!\left(\frac{x-x_i}{h}\right)$ donne une courbe lisse, indépendante de l'origine des classes.

## 2. Boîte à moustaches de Tukey

Les bornes des moustaches $Q_1 - 1{,}5\,\mathrm{IQR}$ et $Q_3 + 1{,}5\,\mathrm{IQR}$ correspondent, pour une loi normale, à $\mu \pm 2{,}698\sigma$ : environ 0,7 % des valeurs les dépassent. Avec de grands échantillons, il est donc normal de voir quelques points isolés. Une **encoche** de largeur $\pm 1{,}58\,\mathrm{IQR}/\sqrt n$ autour de la médiane donne un repère visuel : deux encoches qui ne se chevauchent pas suggèrent des médianes différentes.

## 3. Régression polynomiale

Le modèle $y = \beta_0 + \beta_1 x + \dots + \beta_d x^d + \varepsilon$ est linéaire **en ses paramètres** : on l'ajuste par moindres carrés, $\hat\beta = (X^\top X)^{-1}X^\top y$. Au point $x_0$, avec $x_0^\top = (1, x_0, \dots, x_0^d)$ :

$$\text{confiance : } \hat y_0 \pm t_{1-\alpha/2;\,n-d-1}\,s\sqrt{x_0^\top(X^\top X)^{-1}x_0}, \qquad \text{prédiction : } \hat y_0 \pm t\,s\sqrt{1 + x_0^\top(X^\top X)^{-1}x_0}.$$

Le $R^2$ augmente toujours avec le degré ; le **$R^2$ ajusté**, $1-(1-R^2)\frac{n-1}{n-d-1}$, pénalise les paramètres inutiles. Un degré élevé suit le bruit (surajustement) et devient très instable en extrapolation (phénomène de Runge).

## 4. Corrélation de Pearson

$r = \frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2\sum(y_i-\bar y)^2}}$ mesure l'intensité de la relation **linéaire**. Le quartet d'Anscombe (1973) montre quatre jeux de données de même $r = 0{,}82$ et de formes complètement différentes : un graphique est indispensable.

## Références

- J. W. Tukey, *Exploratory Data Analysis*, 1977.
- F. J. Anscombe, « Graphs in Statistical Analysis », *The American Statistician*, 27 (1973).
- D. W. Scott, *Multivariate Density Estimation*, Wiley.
- W. S. Cleveland, *Visualizing Data*, Hobart Press.
