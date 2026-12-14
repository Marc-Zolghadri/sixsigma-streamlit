# Concepts de base

## À quoi sert cet outil ?

Cet outil teste si **deux groupes ont la même dispersion**. Exemples :

- Le tour T2 est-il plus dispersé que le tour T1 ?
- La nouvelle méthode de réglage a-t-elle réduit la variation ?
- Deux instruments ont-ils la même répétabilité ?

Il sert aussi à vérifier une condition d'autres tests (par exemple le test de Student à variances égales).

## Les mots à connaître

| Mot | Signification |
|---|---|
| **H₀** | Les deux groupes ont la même variance. |
| **Hₐ** | Les variances diffèrent, ou l'une est plus grande. |
| **Test F** | Compare le rapport des variances. Il suppose des données normales. |
| **Test de Levene** | Compare les écarts à la moyenne de chaque groupe. Il est robuste. |
| **Test de Brown-Forsythe** | Comme Levene, mais avec les écarts à la médiane. Il est le plus robuste. |

## Quel test croire ?

| Situation | Test à retenir |
|---|---|
| Les deux groupes sont normaux (vérifiés) | Test F (le plus puissant) |
| Doute sur la normalité, distribution symétrique | Levene |
| Distribution asymétrique ou valeurs extrêmes | Brown-Forsythe |

Quand les trois tests concluent de la même façon, la conclusion est solide.

## Un exemple simple

Une étude pilote compare 40 pièces avant et 40 pièces après une amélioration.

- Avant : s = 0,0100 mm. Après : s = 0,0051 mm.
- Test F : p = 0,00005. Brown-Forsythe : p = 0,0001.
- On rejette H₀ : la dispersion a vraiment diminué. L'écart-type est presque divisé par deux.

## Comment utiliser la page

1. Choisissez la saisie : données (deux colonnes, ou valeurs + groupe) ou statistiques résumées.
2. Choisissez Hₐ et α.
3. Lisez le test F, puis le tableau qui compare F, Levene et Brown-Forsythe (avec des données).
4. Vérifiez la normalité de chaque groupe avant de retenir le test F.

## Erreurs fréquentes

- Faire confiance au test F avec des données non normales.
- Conclure « même dispersion » parce que p > 0,05 avec 10 valeurs par groupe : ces tests manquent de puissance avec peu de données.
- Comparer des étendues ou des écarts-types « à l'œil » sans test.

## Pour résumer

- Le test F est puissant mais fragile.
- Levene et Brown-Forsythe sont robustes.
- Comparer des dispersions demande beaucoup de données.

# Pour aller plus loin

## 1. Test F

Sous $H_0 : \sigma_1^2 = \sigma_2^2$ et pour des données normales, $F = s_1^2/s_2^2 \sim F_{n_1-1,\,n_2-1}$. Pour $H_a : \sigma_1^2 \ne \sigma_2^2$, la p-value vaut $2\min\{P(F \le f),\ P(F \ge f)\}$.

## 2. Tests de Levene et de Brown-Forsythe

On transforme les données en écarts absolus $z_{ij} = |x_{ij} - c_j|$, avec $c_j$ la moyenne (Levene, 1960) ou la médiane (Brown et Forsythe, 1974) du groupe $j$. On fait ensuite une ANOVA à un facteur sur les $z_{ij}$ :

$$W = \frac{(N-k)}{(k-1)}\cdot\frac{\sum_j n_j(\bar z_{j}-\bar z)^2}{\sum_j\sum_i (z_{ij}-\bar z_j)^2} \sim F_{k-1,\,N-k} \text{ (approximativement)}.$$

Avec deux groupes, cela revient à un test t sur les écarts absolus. Le centrage sur la médiane rend le test robuste aux lois asymétriques, au prix d'une légère perte de puissance pour des lois normales. Conover, Johnson et Johnson (1981) ont comparé 56 tests et recommandent la version « médiane ».

## 3. Plus de deux groupes

- **Bartlett** : test du rapport de vraisemblance sous normalité ; très sensible à la non-normalité.
- **Levene / Brown-Forsythe** : s'étendent directement à $k$ groupes.

## 4. Données appariées

Pour deux mesures d'une même unité (avant / après sur les mêmes pièces), les variances ne sont pas indépendantes. Le test de **Pitman-Morgan** utilise la corrélation entre $X_1+X_2$ et $X_1-X_2$ : elle est nulle si et seulement si les variances sont égales.

## Références

- H. Levene, « Robust tests for equality of variances », in *Contributions to Probability and Statistics*, 1960.
- M. B. Brown, A. B. Forsythe, « Robust tests for the equality of variances », *JASA*, 69 (1974).
- W. J. Conover, M. E. Johnson, M. M. Johnson, « A comparative study of tests for homogeneity of variances », *Technometrics*, 23 (1981).
