# Concepts de base

## À quoi sert cet outil ?

Cette page explique **comment décider avec des données**. Elle sert de base à tous les tests du site (moyennes, variances, proportions, ANOVA, régression…).

Elle contient trois parties, dans l'onglet **Outil** :

1. **La démarche** : les hypothèses, la p-value et les étapes d'un test.
2. **Visualiser la p-value** : vous saisissez un cas et la page montre la p-value sur la courbe.
3. **Risques α, β et puissance** : vous voyez comment la taille de l'échantillon change le risque de manquer un effet.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **H₀ (hypothèse nulle)** | « Rien n'a changé », « pas de différence ». Elle contient toujours le signe =. |
| **Hₐ ou H₁ (hypothèse alternative)** | Ce que vous voulez démontrer : « la moyenne a changé », « elle a augmenté »… |
| **Test bilatéral** | Hₐ : « différent » (dans un sens ou dans l'autre). |
| **Test unilatéral** | Hₐ : « plus grand » ou « plus petit ». |
| **Statistique de test** | Nombre calculé à partir des données qui mesure l'écart à H₀, en tenant compte du hasard. |
| **p-value** | Probabilité d'obtenir un écart au moins aussi grand que celui observé, **si H₀ est vraie**. |
| **α** | Risque de fausse alarme accepté : conclure à un effet qui n'existe pas. Souvent 5 %. |
| **β** | Risque de manquer un effet qui existe. |
| **Puissance (1 − β)** | Probabilité de détecter un effet qui existe. |

## Le raisonnement, avec une image

Vous lancez une pièce de monnaie 10 fois et obtenez 9 « pile ».

- H₀ : la pièce est équilibrée.
- Si H₀ est vraie, obtenir 9 « pile » ou plus (ou 9 « face » ou plus) a une probabilité d'environ 2 %. C'est la p-value.
- 2 % est plus petit que α = 5 % : ce résultat est trop rare pour une pièce équilibrée. On **rejette H₀** : la pièce est probablement truquée.

## Les cinq étapes d'un test

1. Écrivez H₀ et Hₐ à partir du problème.
2. Choisissez α **avant** de regarder les données.
3. Choisissez le test adapté (page **Choisir un test**) et vérifiez ses conditions.
4. Calculez la statistique et la p-value.
5. Décidez, puis concluez **avec les mots du métier**.

## Comment décider

| p-value | Décision | Ce que vous pouvez dire |
|---|---|---|
| p ≤ α | Rejeter H₀ | « Les données montrent une différence significative. » |
| p > α | Ne pas rejeter H₀ | « Les données ne permettent pas de conclure à une différence. » |

## Les deux risques

| | En réalité, H₀ est vraie | En réalité, H₀ est fausse |
|---|---|---|
| **Vous rejetez H₀** | Fausse alarme (risque α) | Bonne décision (puissance) |
| **Vous ne rejetez pas H₀** | Bonne décision | Effet manqué (risque β) |

Exemple en atelier : α est le risque d'arrêter la ligne pour rien ; β est le risque de laisser passer un vrai défaut.

## Ce qui augmente la puissance

- Un **échantillon plus grand**.
- Un **effet plus grand** à détecter.
- Une **dispersion plus petite** (meilleur moyen de mesure, données appariées).
- Un α plus grand (mais plus de fausses alarmes).

## Comment utiliser la page

- Onglet **Visualiser la p-value** : saisissez μ₀, la moyenne observée, σ et n, puis choisissez Hₐ. La zone colorée sous la courbe est la p-value.
- Onglet **Risques α, β et puissance** : faites varier l'écart réel, n et α. Regardez comment β et la puissance changent.

## Erreurs fréquentes

- Dire que la p-value est « la probabilité que H₀ soit vraie ». C'est faux.
- Dire « p > 0,05, donc il n'y a pas de différence ». L'échantillon est peut-être trop petit.
- Confondre **significatif** et **important**. Avec un très grand n, un écart minuscule devient significatif.
- Choisir Hₐ ou α après avoir vu les données.

## Pour résumer

- Un test mesure si l'écart observé peut s'expliquer par le hasard.
- La p-value est petite quand le hasard explique mal l'écart.
- Regardez toujours aussi l'intervalle de confiance : il dit **de combien**.

# Pour aller plus loin

## 1. Cadre de Neyman-Pearson

Un test est une règle de décision fondée sur une statistique $T$ et une région de rejet $\mathcal R$ telle que

$$P(T \in \mathcal R \mid H_0) \le \alpha.$$

Pour un écart réel $\theta$ sous $H_1$, la **puissance** vaut $\pi(\theta) = P(T \in \mathcal R \mid \theta)$ et $\beta(\theta) = 1-\pi(\theta)$. Le lemme de **Neyman-Pearson** (1933) montre que, pour deux hypothèses simples, le test du rapport de vraisemblance est le plus puissant à niveau α fixé.

## 2. La p-value

La p-value est le plus petit niveau α auquel on rejetterait $H_0$ avec les données observées. Pour un test $z$ d'une moyenne ($\sigma$ connu) :

$$z = \frac{\bar x-\mu_0}{\sigma/\sqrt n}, \qquad p = \begin{cases} 2\,[1-\Phi(|z|)] & H_a : \mu \ne \mu_0\\ 1-\Phi(z) & H_a : \mu > \mu_0 \\ \Phi(z) & H_a : \mu < \mu_0\end{cases}$$

Propriété clé : sous $H_0$ (et pour une statistique continue), la p-value suit une **loi uniforme** sur [0 ; 1]. Une p-value inférieure à 0,05 apparaît donc dans 5 % des cas quand $H_0$ est vraie.

## 3. Puissance d'un test z

Pour $H_a : \mu \ne \mu_0$ et un écart réel $\delta = \mu-\mu_0$ :

$$\pi(\delta) = \Phi\!\left(-z_{1-\alpha/2} + \frac{\delta\sqrt n}{\sigma}\right) + \Phi\!\left(-z_{1-\alpha/2} - \frac{\delta\sqrt n}{\sigma}\right).$$

D'où la taille d'échantillon pour une puissance $1-\beta$ :

$$n = \left(\frac{(z_{1-\alpha/2} + z_{1-\beta})\,\sigma}{\delta}\right)^2.$$

Exemple : détecter un écart de $0{,}5\sigma$ avec α = 5 % et une puissance de 90 % demande $n = ((1{,}96+1{,}28)/0{,}5)^2 \approx 42$.

## 4. Dualité test – intervalle de confiance

Un test bilatéral de niveau α rejette $H_0 : \theta = \theta_0$ si et seulement si $\theta_0$ est hors de l'intervalle de confiance de niveau $1-\alpha$. L'intervalle apporte plus d'information : il donne la décision **et** l'ampleur plausible de l'effet.

## 5. Ce que la p-value n'est pas

La déclaration de l'American Statistical Association (Wasserstein et Lazar, 2016) rappelle six principes, dont :

- la p-value ne mesure ni la probabilité que $H_0$ soit vraie, ni la probabilité que les données soient dues au hasard seul ;
- une conclusion ne doit pas reposer sur le seul franchissement du seuil 0,05 ;
- la p-value ne mesure ni la taille ni l'importance d'un effet.

La probabilité que $H_0$ soit vraie sachant les données relève d'un raisonnement **bayésien** : elle dépend aussi de la plausibilité de $H_0$ avant l'expérience.

## 6. Tests multiples

Avec $m$ tests au niveau α, la probabilité d'au moins une fausse alarme est $1-(1-\alpha)^m$. Corrections : **Bonferroni** ($\alpha/m$ par test), **Holm** (séquentielle, plus puissante), **Benjamini-Hochberg** (contrôle du taux de fausses découvertes).

## Références

- J. Neyman, E. S. Pearson, « On the problem of the most efficient tests of statistical hypotheses », *Phil. Trans. R. Soc. A*, 1933.
- R. L. Wasserstein, N. A. Lazar, « The ASA Statement on p-Values: Context, Process, and Purpose », *The American Statistician*, 70 (2016).
- E. L. Lehmann, J. P. Romano, *Testing Statistical Hypotheses*, Springer.
- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitre 9.
