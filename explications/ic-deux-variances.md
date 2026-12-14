# Concepts de base

## À quoi sert cet outil ?

Cet outil estime **le rapport entre les dispersions** de deux groupes. Exemple : « le tour T2 a un écart-type 1,2 à 2,7 fois plus grand que le tour T1, avec 95 % de confiance ».

En qualité, la dispersion compte souvent plus que la moyenne : on peut recentrer une machine facilement, mais réduire sa dispersion demande d'agir sur le procédé.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Variance** | Écart-type au carré. |
| **Rapport des variances** | s₁² / s₂². Il vaut 1 si les deux dispersions sont égales. |
| **Rapport des écarts-types** | s₁ / s₂ : plus facile à interpréter (même unité que les données). |

## Comment lire l'intervalle

| L'intervalle du rapport… | Conclusion |
|---|---|
| contient 1 | Pas de différence de dispersion démontrée. |
| est entièrement au-dessus de 1 | Le groupe 1 est plus dispersé. |
| est entièrement au-dessous de 1 | Le groupe 1 est moins dispersé. |

## Un exemple simple

25 pièces par tour : s(T1) = 0,0051 mm, s(T2) = 0,0091 mm.

- Rapport des écarts-types T2 / T1 : 1,79.
- IC à 95 % du rapport des écarts-types : environ [1,18 ; 2,69].
- L'intervalle ne contient pas 1 : T2 est plus dispersé, de 18 % à 169 % de plus.

## Attention à la normalité

Cet intervalle (méthode F) est **très sensible** à la non-normalité, même avec beaucoup de données. Vérifiez la normalité de chaque groupe. En cas de doute, regardez les tests de Levene et de Brown-Forsythe (page **Test · deux variances**).

## Comment utiliser la page

1. Choisissez la saisie : données ou statistiques résumées (n et s de chaque groupe).
2. Choisissez le niveau de confiance et le type d'intervalle.
3. Lisez l'intervalle du rapport des variances et des écarts-types.

## Pour résumer

- On compare des dispersions par un **rapport**, pas par une différence.
- Si l'intervalle contient 1, la différence n'est pas démontrée.
- La méthode suppose des données normales.

# Pour aller plus loin

## 1. Construction

Pour deux échantillons normaux indépendants :

$$F = \frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2} \sim F_{n_1-1,\;n_2-1}.$$

D'où l'intervalle du rapport $\sigma_1^2/\sigma_2^2$ :

$$\left[\frac{s_1^2}{s_2^2}\cdot\frac{1}{F_{1-\alpha/2;\,n_1-1,\,n_2-1}} ;\ \frac{s_1^2}{s_2^2}\cdot\frac{1}{F_{\alpha/2;\,n_1-1,\,n_2-1}}\right].$$

L'intervalle du rapport des écarts-types s'obtient en prenant la racine carrée des bornes.

## 2. Pourquoi la méthode F est-elle fragile ?

La variance de $S^2$ dépend du **kurtosis** $\kappa$ de la loi : $\operatorname{Var}(S^2) \approx \frac{\sigma^4}{n}\left(\kappa - 1 + \frac{2}{n-1}\right)$, avec $\kappa = 3$ pour la loi normale. Pour une loi à queues plus épaisses, $S^2$ varie davantage que ne le suppose la loi F : le risque réel peut être plusieurs fois supérieur à α (Box, 1953). Le théorème central limite ne corrige pas ce défaut.

## 3. Alternatives robustes

- **Levene** : ANOVA sur les écarts absolus $|x_{ij} - \bar x_j|$.
- **Brown-Forsythe** : ANOVA sur $|x_{ij} - \tilde x_j|$ (écarts à la médiane), plus robuste aux lois asymétriques.
- **Bootstrap** du rapport des écarts-types.

## 4. Taille d'échantillon

Les comparaisons de dispersion demandent de grands échantillons. Pour détecter un rapport d'écarts-types de 1,5 avec α = 5 % et une puissance de 80 %, il faut environ 50 valeurs par groupe ; pour un rapport de 1,2, environ 240.

## Références

- G. E. P. Box, « Non-normality and tests on variances », *Biometrika*, 40 (1953).
- M. B. Brown, A. B. Forsythe, « Robust tests for the equality of variances », *JASA*, 69 (1974).
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, section 7.3.3.
