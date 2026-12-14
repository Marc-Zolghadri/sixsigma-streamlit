# Concepts de base

## À quoi sert cet outil ?

Cet outil estime **l'écart entre deux proportions**, avec une plage de valeurs plausibles. Exemple : « le fournisseur B a de 0,4 à 5,1 points de défectueux de plus que le fournisseur A, avec 95 % de confiance ».

## Les mots à connaître

| Mot | Signification |
|---|---|
| **p̂₁, p̂₂** | Proportions observées dans les deux groupes. |
| **Différence** | p̂₁ − p̂₂, en points de pourcentage. |
| **Intervalle de confiance** | Plage plausible pour la vraie différence p₁ − p₂. |

## Un exemple simple

- Fournisseur A : 18 pièces défectueuses sur 600 (3,0 %).
- Fournisseur B : 33 pièces défectueuses sur 580 (5,7 %).
- Différence B − A : 2,7 points.
- IC à 95 % (Newcombe) : environ [0,4 ; 5,1] points. 0 n'est pas dans l'intervalle : B est moins bon que A.

## Comment lire l'intervalle

- S'il contient 0, la différence n'est pas démontrée.
- S'il est entièrement d'un côté de 0, la différence est significative.
- Sa largeur montre la précision : avec des proportions faibles, il faut souvent des centaines de pièces pour obtenir un intervalle utile.

## Quelle méthode choisir ?

- **Newcombe (score, recommandée)** : fiable même avec peu de défauts.
- **Wald** : formule simple, peu fiable avec de petits effectifs.

## Comment utiliser la page

1. Saisissez, pour chaque groupe, le nombre de succès et l'effectif (ou choisissez les données).
2. Choisissez la méthode et le niveau de confiance.
3. Lisez l'intervalle de la différence.

## Pour résumer

- L'intervalle dit de combien deux taux diffèrent.
- Préférez la méthode de Newcombe.
- Les attributs demandent de grands échantillons.

# Pour aller plus loin

## 1. Intervalle de Wald

$$(\hat p_1-\hat p_2) \pm z_{1-\alpha/2}\sqrt{\frac{\hat p_1(1-\hat p_1)}{n_1}+\frac{\hat p_2(1-\hat p_2)}{n_2}}.$$

Comme pour une proportion, sa couverture est médiocre quand les proportions sont proches de 0 ou 1, ou les effectifs petits.

## 2. Méthode de Newcombe (hybride score)

On calcule d'abord les intervalles de Wilson $[l_1 ; u_1]$ et $[l_2 ; u_2]$ de chaque proportion, puis :

$$\delta_{inf} = (\hat p_1-\hat p_2) - \sqrt{(\hat p_1-l_1)^2 + (u_2-\hat p_2)^2}, \qquad \delta_{sup} = (\hat p_1-\hat p_2) + \sqrt{(u_1-\hat p_1)^2+(\hat p_2-l_2)^2}.$$

Newcombe (1998) compare onze méthodes : celle-ci (sa méthode 10) offre une couverture proche du niveau nominal dans presque toutes les situations.

## 3. Autres mesures de l'écart

- **Risque relatif** $p_1/p_2$ et **rapport de cotes** $\frac{p_1/(1-p_1)}{p_2/(1-p_2)}$, avec des intervalles calculés sur l'échelle logarithmique.
- Pour des taux faibles, le risque relatif est souvent plus parlant que la différence : passer de 0,2 % à 0,1 % divise les défauts par deux, alors que la différence ne vaut que 0,1 point.

## Références

- R. G. Newcombe, « Interval estimation for the difference between independent proportions: comparison of eleven methods », *Statistics in Medicine*, 17 (1998).
- A. Agresti, B. Caffo, « Simple and effective confidence intervals for proportions and differences of proportions », *The American Statistician*, 54 (2000).
