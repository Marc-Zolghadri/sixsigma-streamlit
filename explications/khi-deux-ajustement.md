# Concepts de base

## À quoi sert cet outil ?

Cet outil vérifie si des données suivent une **loi donnée** : normale, Poisson ou exponentielle. Il compare, classe par classe, le **nombre de valeurs observées** au **nombre attendu** si la loi était vraie.

Exemples :

- Le nombre de défauts par panneau suit-il une loi de Poisson (défauts dus au hasard) ?
- Les temps entre pannes suivent-ils une loi exponentielle (taux de panne constant) ?
- Les diamètres suivent-ils une loi normale ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Classe** | Intervalle de valeurs (ou valeur entière) dans lequel on compte les observations. |
| **Effectif observé O** | Nombre de valeurs dans une classe. |
| **Effectif attendu E** | Nombre de valeurs que la loi prévoit dans la classe : n × probabilité de la classe. |
| **χ² (khi-deux)** | Somme, sur les classes, de (O − E)² / E. Plus il est grand, plus les données s'écartent de la loi. |
| **Degrés de liberté ν** | Nombre de classes − 1 − nombre de paramètres estimés. |

## Un exemple simple

On compte les défauts sur 100 panneaux. Moyenne : 1,2 défaut par panneau.

| Défauts | 0 | 1 | 2 | 3 ou plus |
|---|---|---|---|---|
| Observés | 28 | 38 | 22 | 12 |
| Attendus (Poisson, λ = 1,2) | 30,1 | 36,1 | 21,7 | 12,1 |

- χ² ≈ 0,25 ; ν = 4 − 1 − 1 = 2 ; valeur critique à 5 % : 5,99.
- 0,25 < 5,99 : on ne rejette pas la loi de Poisson. Les défauts semblent apparaître au hasard.

## Comment utiliser la page

1. Choisissez les données et la colonne.
2. Choisissez la loi testée (H₀).
3. Choisissez si les paramètres sont **estimés sur les données** (cas habituel) ou **donnés par H₀** (par exemple λ = 2 imposé).
4. Réglez les classes : nombre, correction ± 0,5 pour des données entières, ajout des queues aux classes extrêmes.
5. Gardez un **effectif attendu minimal** de 5 par classe : la page regroupe automatiquement les classes trop petites.
6. Lisez χ², la valeur critique, la p-value et la décision. Regardez le tableau des classes.

## Les règles à respecter

- Au moins 5 valeurs **attendues** par classe (pas observées).
- Au moins 50 valeurs environ au total.
- Retirez un degré de liberté par paramètre estimé sur les données.

## Erreurs fréquentes

- Garder des classes avec un effectif attendu inférieur à 5.
- Oublier de retirer les paramètres estimés des degrés de liberté.
- Utiliser ce test sur des données continues alors qu'un test de Shapiro-Wilk ou d'Anderson-Darling serait plus puissant.

## Pour résumer

- Le test compare des effectifs observés et attendus, classe par classe.
- Il convient bien aux données de comptage (loi de Poisson).
- Il demande des classes assez remplies.

# Pour aller plus loin

## 1. Statistique de Pearson

Avec $K$ classes, des effectifs observés $O_j$ et des probabilités $p_j(\theta)$ sous $H_0$ :

$$\chi^2 = \sum_{j=1}^{K}\frac{(O_j - np_j)^2}{np_j}.$$

Si les paramètres sont fixés par $H_0$, $\chi^2 \to \chi^2_{K-1}$ (Pearson, 1900). Si $m$ paramètres sont estimés **par maximum de vraisemblance sur les effectifs groupés**, $\chi^2 \to \chi^2_{K-1-m}$ (Fisher, 1924).

## 2. Paramètres estimés sur les données brutes

En pratique, on estime souvent les paramètres sur les données **non groupées** ($\bar x$, $s$). Chernoff et Lehmann (1954) ont montré que la loi limite est alors comprise entre $\chi^2_{K-1-m}$ et $\chi^2_{K-1}$. Utiliser $\nu = K-1-m$ rend le test légèrement **trop sévère**. La page affiche aussi la valeur critique à $K-1$ degrés de liberté pour encadrer la décision.

## 3. Condition sur les effectifs attendus

L'approximation par la loi du $\chi^2$ repose sur la normalité asymptotique des effectifs. La règle de Cochran (1954) demande $E_j \ge 5$ ; elle peut être assouplie (aucun $E_j < 1$, au plus 20 % des classes sous 5). Pour de très petits effectifs, on utilise un test exact multinomial ou une simulation.

## 4. Choix des classes

Le résultat dépend du découpage. Pour une loi continue, des classes **équiprobables** sous $H_0$ maximisent la puissance ; un nombre de classes de l'ordre de $2n^{2/5}$ est souvent recommandé (Mann et Wald, 1942). La correction de ± 0,5 aux bornes transforme des valeurs entières en intervalles continus.

## 5. Comparaison avec les autres tests

Le test du $\chi^2$ perd l'information sur l'ordre et la position exacte des valeurs dans chaque classe. Pour une loi continue entièrement spécifiée, les tests fondés sur la fonction de répartition empirique (Anderson-Darling, Kolmogorov-Smirnov) sont en général plus puissants. Le $\chi^2$ reste l'outil naturel pour des **lois discrètes** (Poisson, binomiale) et des données déjà groupées.

## 6. Poisson et surdispersion

Pour une loi de Poisson, la variance égale la moyenne. Un rapport $s^2/\bar x$ nettement supérieur à 1 (**surdispersion**) indique que les défauts arrivent par grappes (causes communes à plusieurs pièces) : on rejette alors la loi de Poisson, et une loi binomiale négative convient souvent mieux. C'est la raison d'être de la carte u' de Laney.

## Références

- K. Pearson, « On the criterion that a given system of deviations from the probable… », *Philosophical Magazine*, 50 (1900).
- H. Chernoff, E. L. Lehmann, « The use of maximum likelihood estimates in χ² tests for goodness of fit », *Annals of Math. Statistics*, 25 (1954).
- W. G. Cochran, « Some methods for strengthening the common χ² tests », *Biometrics*, 10 (1954).
- R. B. D'Agostino, M. A. Stephens, *Goodness-of-Fit Techniques*, Marcel Dekker.
