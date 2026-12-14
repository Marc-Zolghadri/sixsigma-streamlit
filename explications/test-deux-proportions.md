# Concepts de base

## À quoi sert cet outil ?

Cet outil compare **deux proportions**. Exemples :

- Le fournisseur B a-t-il plus de pièces défectueuses que le fournisseur A ?
- Le taux de rebut a-t-il baissé après l'amélioration ?
- Les deux équipes ont-elles le même taux d'erreurs de saisie ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **H₀** | Les deux vraies proportions sont égales. |
| **Hₐ** | Elles sont différentes, ou l'une est plus grande. |
| **Proportion commune** | Proportion calculée en mettant les deux groupes ensemble ; elle sert au test z sous H₀. |
| **Test exact de Fisher** | Test exact, valable même avec de très petits effectifs. |

## Un exemple simple

- Fournisseur A : 18 défectueuses sur 600 (3,0 %).
- Fournisseur B : 33 défectueuses sur 580 (5,7 %).

1. H₀ : même taux. Hₐ : taux différents.
2. Proportion commune : 51 / 1 180 = 4,3 %.
3. Test z : z = −2,27, p-value = 0,023.
4. 0,023 < 0,05 : on rejette H₀. Les taux diffèrent ; B est moins bon.

## Quelle méthode choisir ?

| Méthode | Quand l'utiliser |
|---|---|
| **Test z (proportion commune)** | Effectifs suffisants : au moins 5 à 10 succès et 5 à 10 échecs attendus dans chaque groupe. |
| **Test exact de Fisher** | Petits effectifs ou événements rares. |

## Comment utiliser la page

1. Saisissez le nombre de succès et l'effectif de chaque groupe (ou choisissez les données).
2. Choisissez Hₐ, α et la méthode.
3. Lisez la décision, la p-value et l'intervalle de confiance de la différence.

## Erreurs fréquentes

- Comparer deux pourcentages sans tenir compte des effectifs : 2 sur 10 et 200 sur 1 000 donnent 20 % dans les deux cas, mais pas la même précision.
- Conclure à une amélioration avec très peu d'événements : 3 défauts avant, 1 après, n'est pas une preuve.
- Utiliser ce test pour plus de deux groupes : utilisez le test du khi-deux d'indépendance.

## Pour résumer

- Le test dit si deux taux diffèrent plus que ne l'explique le hasard.
- Le test exact de Fisher est le plus sûr avec peu d'événements.
- L'intervalle de confiance de la différence dit de combien.

# Pour aller plus loin

## 1. Test z à proportion commune

Sous $H_0 : p_1 = p_2 = p$, on estime $p$ par $\bar p = \frac{x_1+x_2}{n_1+n_2}$ et

$$z = \frac{\hat p_1-\hat p_2}{\sqrt{\bar p(1-\bar p)\left(\frac{1}{n_1}+\frac{1}{n_2}\right)}} \approx \mathcal N(0,1).$$

$z^2$ est exactement la statistique du khi-deux de Pearson sur le tableau 2 × 2 (sans correction de continuité). La correction de Yates, qui retire 0,5 aux écarts absolus, rend le test plus conservateur.

## 2. Test exact de Fisher

On conditionne sur les totaux des lignes et des colonnes du tableau 2 × 2. Sous $H_0$, le nombre $X$ de succès du groupe 1 suit alors une loi **hypergéométrique** :

$$P(X = k) = \frac{\binom{n_1}{k}\binom{n_2}{m-k}}{\binom{n_1+n_2}{m}}, \qquad m = x_1 + x_2.$$

La p-value additionne les probabilités des tableaux au moins aussi extrêmes que le tableau observé. Le test est exact, mais conservateur à cause du caractère discret de la loi.

## 3. Données appariées

Si les mêmes unités sont classées deux fois (par deux contrôleurs, ou avant / après sur les mêmes pièces), les proportions ne sont pas indépendantes. On utilise le test de **McNemar**, qui ne regarde que les paires discordantes $b$ et $c$ : $\chi^2 = \frac{(b-c)^2}{b+c}$ à 1 degré de liberté.

## 4. Taille d'échantillon

Pour détecter $p_1$ face à $p_2$ (bilatéral, groupes égaux) :

$$n \approx \frac{\left(z_{1-\alpha/2}\sqrt{2\bar p(1-\bar p)} + z_{1-\beta}\sqrt{p_1(1-p_1)+p_2(1-p_2)}\right)^2}{(p_1-p_2)^2}.$$

Exemple : détecter un passage de 3 % à 5 % avec une puissance de 80 % demande environ 1 500 pièces par groupe.

## Références

- R. A. Fisher, *Statistical Methods for Research Workers*, 1925.
- Q. McNemar, « Note on the sampling error of the difference between correlated proportions », *Psychometrika*, 12 (1947).
- J. L. Fleiss, B. Levin, M. C. Paik, *Statistical Methods for Rates and Proportions*, Wiley.
