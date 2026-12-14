# Concepts de base

## À quoi sert cet outil ?

Cette page **analyse** les résultats d'un plan factoriel 2ᵏ. Elle répond à trois questions :

1. **Quels facteurs et quelles interactions** ont un effet réel sur la réponse ?
2. **De combien** chacun change-t-il la réponse ?
3. **Le modèle obtenu est-il fiable ?**

Les données viennent du plan construit sur la page **1. Construire**, ou d'un fichier.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Effet d'un facteur** | Moyenne de la réponse au niveau haut, moins moyenne au niveau bas. |
| **Coefficient** | La moitié de l'effet. C'est le nombre utilisé dans l'équation du modèle. |
| **Effet d'interaction A×B** | Mesure de combien l'effet de A change selon le niveau de B. |
| **Terme significatif** | Effet trop grand pour venir du hasard (p ≤ α). |
| **Modèle** | Équation qui prédit la réponse à partir des facteurs. |
| **R², R² ajusté, R² prédit** | Qualité du modèle : part de la variation expliquée ; version corrigée du nombre de termes ; capacité à prédire de nouveaux essais. |
| **Résidu** | Écart entre la valeur mesurée et la valeur prédite par le modèle. |
| **Courbure** | La réponse au centre du domaine n'est pas la moyenne des coins : la relation n'est pas linéaire. |

## Calculer un effet à la main

Plan 2² sur la rugosité (µm) :

| Vitesse | Avance | Ra |
|---|---|---|
| − | − | 0,45 |
| + | − | 0,33 |
| − | + | 0,85 |
| + | + | 0,80 |

- Effet de la vitesse = moyenne au niveau + − moyenne au niveau − = (0,33 + 0,80)/2 − (0,45 + 0,85)/2 = **−0,085**.
- Effet de l'avance = (0,85 + 0,80)/2 − (0,45 + 0,33)/2 = **+0,435**.
- Interaction : à avance basse, la vitesse fait −0,12 ; à avance haute, −0,05. L'interaction vaut (−0,05 − (−0,12))/2 = **+0,035**.

L'avance a l'effet le plus fort : augmenter l'avance dégrade beaucoup l'état de surface.

## Comment utiliser la page

1. Choisissez la source : le plan en cours ou un fichier (colonnes des facteurs + réponse).
2. Choisissez la réponse et l'**ordre maximal des interactions**.
3. Retirez du modèle les termes non significatifs, en gardant les effets principaux qui composent une interaction retenue.
4. Gardez le **test de courbure** si le plan a des points centraux.
5. Lisez l'encadré des termes significatifs, puis les onglets :
   - **Effets** : tableau des effets et coefficients, diagramme de Pareto des effets, graphiques de probabilité normale des effets ;
   - **ANOVA** : tableau d'analyse de la variance ;
   - **Modèle** : équation en unités codées et en unités réelles ;
   - **Résidus** : vérification des hypothèses.
6. Passez à la page **3. Graphiques** pour visualiser et optimiser.

## Comment lire les graphiques des effets

- **Pareto des effets** : les barres qui dépassent la ligne de référence sont significatives.
- **Probabilité normale des effets** : les effets nuls s'alignent sur une droite ; les effets réels s'en écartent.

## Plan sans répétition

Sans répétition ni point central, il n'y a pas de mesure directe du bruit. La page utilise alors la **méthode de Lenth** : elle estime le bruit à partir des plus petits effets, supposés nuls. Dès que vous retirez des termes négligeables, la page passe à un test t classique.

## Comment lire les résidus

- Graphique de probabilité normale : les points doivent suivre une droite.
- Résidus en fonction des valeurs prédites : nuage sans forme (pas d'entonnoir).
- Résidus dans l'ordre des essais : pas de tendance (sinon, une dérive a eu lieu pendant les essais).

## Erreurs fréquentes

- Retirer un effet principal non significatif qui fait partie d'une interaction significative.
- Interpréter un effet principal sans regarder l'interaction qui le concerne.
- Oublier les essais de confirmation.

## Pour résumer

- Un effet est la différence des moyennes entre niveau haut et niveau bas.
- Les termes significatifs forment le modèle.
- Vérifiez les résidus et la courbure avant de conclure.

# Pour aller plus loin

## 1. Modèle

En unités codées $x_j \in \{-1;+1\}$ :

$$y = \beta_0 + \sum_j \beta_j x_j + \sum_{j<l}\beta_{jl}x_jx_l + \sum_{j<l<m}\beta_{jlm}x_jx_lx_m + \dots + \varepsilon.$$

Grâce à l'orthogonalité ($X^\top X = N I$) : $\hat\beta = X^\top y/N$, **effet** $= 2\hat\beta$, et $\operatorname{Var}(\hat\beta) = \sigma^2/N$ pour tous les termes.

## 2. Tests

Avec des répétitions, $s^2$ = carré moyen résiduel à $\nu$ degrés de liberté, et

$$t_j = \frac{\hat\beta_j}{s/\sqrt N} \sim t_\nu \text{ sous } H_0 : \beta_j = 0.$$

Dans le tableau d'ANOVA, chaque terme a 1 degré de liberté et $SC_j = N\hat\beta_j^2$.

## 3. Méthode de Lenth (1989)

Pour un plan non répété, avec les effets $c_j$ :

$$s_0 = 1{,}5\,\operatorname{médiane}|c_j|, \qquad PSE = 1{,}5\,\operatorname{médiane}\{|c_j| : |c_j| < 2{,}5\,s_0\}.$$

Le **pseudo-écart-type** PSE estime l'écart-type des effets à partir des effets supposés nuls (principe de parcimonie). On compare $t_j = c_j/PSE$ à une loi de Student à $m/3$ degrés de liberté ($m$ = nombre d'effets).

## 4. Qualité du modèle

$$R^2 = 1-\frac{SC_{rés}}{SC_T}, \qquad R^2_{aj} = 1-\frac{SC_{rés}/(N-p)}{SC_T/(N-1)}, \qquad R^2_{préd} = 1 - \frac{PRESS}{SC_T},$$

avec $PRESS = \sum\left(\frac{e_i}{1-h_{ii}}\right)^2$ (erreur de prédiction en validation croisée « un-contre-tous »). Un $R^2_{préd}$ très inférieur au $R^2$ signale un modèle surajusté.

## 5. Courbure

Avec $n_c$ points centraux de moyenne $\bar y_C$ et $N$ points factoriels de moyenne $\bar y_F$ :

$$SC_{courbure} = \frac{N n_c(\bar y_F - \bar y_C)^2}{N + n_c} \quad (1 \text{ ddl}).$$

Une courbure significative indique qu'au moins un $\beta_{jj}$ (terme quadratique) est non nul : le modèle linéaire n'est valable qu'aux coins ; il faut un plan pour surface de réponse (composite centré, Box-Behnken).

## 6. Hypothèses et diagnostics

Les tests supposent des erreurs indépendantes, de même variance et normales. Un entonnoir sur les résidus suggère une transformation de la réponse (logarithme, Box-Cox). Une tendance selon l'ordre des essais révèle une dérive ; la randomisation l'empêche de biaiser les effets, mais elle augmente le bruit.

## 7. Passage aux unités réelles

Avec $x = \frac{X - c}{d}$ ($c$ centre, $d$ demi-étendue), le modèle codé se réécrit en unités réelles. Les coefficients réels dépendent des unités et ne sont **pas** comparables entre eux : on compare l'importance des facteurs avec les coefficients codés.

## Références

- R. V. Lenth, « Quick and easy analysis of unreplicated factorials », *Technometrics*, 31 (1989).
- C. Daniel, « Use of half-normal plots in interpreting factorial two-level experiments », *Technometrics*, 1 (1959).
- D. C. Montgomery, *Design and Analysis of Experiments*, Wiley (chapitre 6).
- G. E. P. Box, J. S. Hunter, W. G. Hunter, *Statistics for Experimenters*, Wiley.
