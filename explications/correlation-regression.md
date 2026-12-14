# Concepts de base

## À quoi sert cet outil ?

Cet outil étudie la **relation entre deux variables mesurées**. Il répond à trois questions :

1. **Y a-t-il une relation ?** (corrélation)
2. **Quelle est son équation ?** (régression : Y = a + b × X)
3. **Quelle valeur de Y prévoir pour une valeur de X donnée ?** (prédiction)

Exemples :

- Le diamètre augmente-t-il avec le nombre de pièces usinées depuis le changement d'outil ?
- La dureté dépend-elle de la température de trempe ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Y (variable expliquée)** | La grandeur que l'on veut expliquer ou prévoir. |
| **X (variable explicative)** | La grandeur dont Y semble dépendre. |
| **Coefficient de corrélation r** | Nombre entre −1 et +1. Proche de +1 : Y augmente avec X. Proche de −1 : Y diminue. Proche de 0 : pas de relation linéaire. |
| **Pente b** | De combien Y change quand X augmente de 1. |
| **Ordonnée à l'origine a** | Valeur de Y quand X = 0. |
| **R²** | Part de la variation de Y expliquée par X (entre 0 et 100 %). |
| **Résidu** | Écart entre une valeur observée de Y et la valeur donnée par la droite. |

## Un exemple simple

On mesure le diamètre toutes les 10 pièces depuis le changement de plaquette.

- Équation : Diamètre = 91,99467 + 0,000118 × Pièces.
- R² = 98 % : l'usure explique presque toute la variation du diamètre.
- p-value de la pente < 0,001 : la relation est significative.
- Prévision : la limite supérieure 92,020 mm est atteinte vers 215 pièces. On décide de changer la plaquette toutes les 170 pièces, avec une marge.

## Corrélation n'est pas causalité

Une forte corrélation ne prouve pas que X **cause** Y.

- Les ventes de glaces et les noyades sont corrélées : la chaleur cause les deux.
- Pour prouver une cause, il faut une explication physique, ou une **expérience** (voir les plans d'expériences).

## Comment utiliser la page

1. Choisissez les données, puis Y et X.
2. Saisissez une valeur de X pour obtenir une prévision de Y.
3. Lisez l'équation, R², les corrélations (Pearson et Spearman) et les p-values.
4. Regardez le nuage de points avec la droite, et les bandes de confiance et de prédiction.
5. Vérifiez les **résidus** : ils doivent être dispersés au hasard, sans forme particulière.

## Comment lire les résidus

| Forme des résidus | Problème |
|---|---|
| Nuage sans forme, centré sur 0 | Aucun : le modèle convient. |
| Courbe (en U ou en cloche) | La relation n'est pas une droite. |
| Entonnoir (dispersion qui grandit) | La dispersion de Y dépend de X. |
| Un point très éloigné | Valeur atypique, à vérifier. |

## Erreurs fréquentes

- Prévoir en dehors de l'intervalle des X observés (extrapolation). La page vous prévient.
- Conclure à une relation sans regarder le graphique.
- Confondre la bande de confiance (pour la **moyenne** de Y) et la bande de prédiction (pour **une nouvelle** valeur de Y).

## Pour résumer

- r mesure la force d'une relation linéaire ; R² la part de variation expliquée.
- L'équation permet de prévoir, à l'intérieur du domaine observé.
- Une corrélation ne prouve pas une cause.

# Pour aller plus loin

## 1. Modèle et moindres carrés

$$Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i, \qquad \varepsilon_i \sim \mathcal N(0,\sigma^2) \text{ i.i.d.}$$

Les estimateurs des moindres carrés minimisent $\sum(y_i - b_0 - b_1x_i)^2$ :

$$b_1 = \frac{S_{xy}}{S_{xx}} = \frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sum(x_i-\bar x)^2}, \qquad b_0 = \bar y - b_1\bar x, \qquad s^2 = \frac{\sum e_i^2}{n-2}.$$

Sous les hypothèses du modèle, ce sont aussi les estimateurs du maximum de vraisemblance, et les meilleurs estimateurs linéaires sans biais (théorème de Gauss-Markov).

## 2. Inférence

$$se(b_1) = \frac{s}{\sqrt{S_{xx}}}, \qquad se(b_0) = s\sqrt{\frac1n + \frac{\bar x^2}{S_{xx}}}, \qquad t = \frac{b_1}{se(b_1)} \sim t_{n-2} \text{ sous } H_0 : \beta_1 = 0.$$

Au point $x_0$ :

$$\text{IC de la moyenne : } \hat y_0 \pm t_{1-\alpha/2;\,n-2}\,s\sqrt{\frac1n + \frac{(x_0-\bar x)^2}{S_{xx}}}, \qquad \text{IP : } \hat y_0 \pm t\,s\sqrt{1 + \frac1n + \frac{(x_0-\bar x)^2}{S_{xx}}}.$$

Les bandes s'évasent loin de $\bar x$ : la prédiction devient moins précise aux extrémités.

## 3. R² et corrélation

$$R^2 = 1 - \frac{SC_{rés}}{SC_T} = r^2, \qquad r = \frac{S_{xy}}{\sqrt{S_{xx}S_{yy}}}.$$

Le test $H_0 : \rho = 0$ utilise $t = r\sqrt{\frac{n-2}{1-r^2}} \sim t_{n-2}$ ; il est identique au test de la pente. Le coefficient de **Spearman** est la corrélation de Pearson calculée sur les rangs : il mesure une relation **monotone**, même non linéaire, et résiste aux valeurs extrêmes.

## 4. Diagnostics

- **Résidus standardisés** $e_i/(s\sqrt{1-h_{ii}})$, avec le **levier** $h_{ii} = \frac1n + \frac{(x_i-\bar x)^2}{S_{xx}}$ : un point à fort levier (X extrême) peut à lui seul fixer la pente.
- **Distance de Cook** : influence d'un point sur l'ensemble des coefficients.
- **Normalité des résidus** : droite de Henry des résidus.
- **Indépendance** : pour des données dans l'ordre du temps, test de Durbin-Watson.

## 5. Régression et étalonnage inverse

Pour trouver le X qui donne une valeur cible $y^*$ (par exemple le nombre de pièces où le diamètre atteint la LSS), on résout $\hat x^* = (y^* - b_0)/b_1$. L'incertitude de $\hat x^*$ s'obtient par la méthode de Fieller ou par la méthode delta ; elle est d'autant plus grande que la pente est faible.

## 6. Erreurs sur X

Le modèle suppose X mesuré sans erreur. Si X est lui-même bruité, la pente est **biaisée vers 0** (dilution de la régression). On utilise alors une régression de Deming ou orthogonale.

## Références

- N. R. Draper, H. Smith, *Applied Regression Analysis*, Wiley.
- D. C. Montgomery, E. A. Peck, G. G. Vining, *Introduction to Linear Regression Analysis*, Wiley.
- R. D. Cook, « Detection of influential observations in linear regression », *Technometrics*, 19 (1977).
