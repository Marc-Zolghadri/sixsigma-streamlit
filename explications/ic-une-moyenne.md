# Concepts de base

## À quoi sert cet outil ?

Vous avez mesuré quelques pièces. Leur moyenne est, par exemple, 25,003 mm. Mais la moyenne **de toute la production** n'est sûrement pas exactement 25,003 mm.

L'**intervalle de confiance** (IC) donne une **plage de valeurs plausibles** pour la vraie moyenne. Exemple : « la vraie moyenne est entre 25,001 et 25,005 mm, avec 95 % de confiance ».

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Moyenne de l'échantillon x̄** | Moyenne des n valeurs mesurées. |
| **Vraie moyenne μ** | Moyenne de toute la population (inconnue). |
| **Niveau de confiance** | Proportion des intervalles qui contiendraient μ si l'on répétait l'étude de nombreuses fois. Souvent 95 %. |
| **Marge d'erreur** | Demi-largeur de l'intervalle : x̄ ± marge. |
| **Erreur type** | s / √n : précision de la moyenne. |
| **Intervalle unilatéral** | Une seule borne : « la moyenne est au moins… » ou « au plus… ». |

## Un exemple simple

Temps de changement d'outil (min) sur 12 interventions : moyenne 5,45 ; écart-type 0,53.

1. Erreur type : 0,53 / √12 = 0,153.
2. Pour 95 % et 11 degrés de liberté, le coefficient de Student vaut 2,201.
3. Marge : 2,201 × 0,153 = 0,34.
4. IC à 95 % : **[5,11 ; 5,79] min**.

L'objectif est 5 min. La valeur 5 n'est pas dans l'intervalle : la vraie moyenne est probablement supérieure à l'objectif.

## Ce qui change la largeur de l'intervalle

| Si… | l'intervalle devient… |
|---|---|
| vous avez **plus de données** | plus étroit (il faut 4 fois plus de données pour le diviser par 2) |
| les données sont **plus dispersées** | plus large |
| vous voulez **plus de confiance** (99 %) | plus large |

## Comment utiliser la page

1. Choisissez la saisie : **données** ou **statistiques résumées** (n, moyenne, écart-type).
2. Choisissez le niveau de confiance.
3. Choisissez le type d'intervalle : bilatéral, ou une seule borne.
4. Si l'écart-type de la population est connu (rare), cochez la méthode z.
5. Lisez l'intervalle, le graphique et la vérification de normalité.

## Comment interpréter correctement

- Bonne phrase : « Avec 95 % de confiance, la vraie moyenne est entre 5,11 et 5,79 min. »
- Mauvaise phrase : « 95 % des pièces sont entre 5,11 et 5,79. » L'IC concerne la **moyenne**, pas les pièces individuelles.

## Les conditions à respecter

- Les mesures sont indépendantes.
- Les données suivent à peu près une loi normale, ou n est assez grand (30 ou plus environ).

## Pour résumer

- L'IC donne la précision de l'estimation de la moyenne.
- Il se resserre quand n augmente, selon √n.
- Il concerne la moyenne, pas les valeurs individuelles.

# Pour aller plus loin

## 1. Construction

Si $X_1,\dots,X_n$ sont i.i.d. $\mathcal N(\mu,\sigma^2)$, alors la **quantité pivot**

$$T = \frac{\bar X - \mu}{S/\sqrt n} \sim t_{n-1}$$

a une loi qui ne dépend d'aucun paramètre inconnu. De $P(-t_{1-\alpha/2} \le T \le t_{1-\alpha/2}) = 1-\alpha$, on tire

$$\bar x \pm t_{1-\alpha/2;\,n-1}\,\frac{s}{\sqrt n}.$$

Bornes unilatérales : $\bar x - t_{1-\alpha;\,n-1}\,s/\sqrt n$ (borne inférieure) ou $\bar x + t_{1-\alpha;\,n-1}\,s/\sqrt n$ (borne supérieure).

Si $\sigma$ est connu : $\bar x \pm z_{1-\alpha/2}\,\sigma/\sqrt n$.

## 2. Sens fréquentiste du niveau de confiance

Le paramètre $\mu$ est fixe ; c'est l'**intervalle** qui est aléatoire. Sur un grand nombre de répétitions de l'expérience, une proportion $1-\alpha$ des intervalles construits contient $\mu$. Une fois l'intervalle calculé, il contient $\mu$ ou ne le contient pas : on ne peut pas lui attribuer la probabilité 95 % au sens strict. L'interprétation « probabilité 95 % que $\mu$ soit dans l'intervalle » relève d'un **intervalle de crédibilité** bayésien (qui coïncide ici avec l'IC fréquentiste sous une loi a priori non informative).

## 3. Robustesse

L'intervalle de Student est robuste à une non-normalité modérée grâce au théorème central limite, surtout pour des lois symétriques. Pour des lois très asymétriques et de petits échantillons, le taux de couverture réel s'écarte du taux annoncé. Alternatives : transformation (logarithme), intervalle **bootstrap** (percentile ou BCa), intervalle sur la médiane fondé sur les statistiques d'ordre.

## 4. Ne pas confondre trois intervalles

| Intervalle | Contient… | Largeur quand $n \to \infty$ |
|---|---|---|
| De confiance | la moyenne $\mu$ | tend vers 0 |
| De prédiction | la **prochaine** observation | tend vers $2z\sigma$ ; $\bar x \pm t\,s\sqrt{1+1/n}$ |
| De tolérance | une proportion $P$ de la **population**, avec une confiance $\gamma$ | tend vers $\mu \pm z_{(1+P)/2}\sigma$ |

Pour garantir qu'une proportion de pièces respecte une limite, c'est l'**intervalle de tolérance** qu'il faut, pas l'IC.

## 5. Taille d'échantillon

Pour une marge $E$ : $n \approx (z_{1-\alpha/2}\,\sigma/E)^2$, à corriger itérativement avec $t$ si $n$ est petit (page **Taille d'échantillon**).

## Références

- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitre 8.
- G. J. Hahn, W. Q. Meeker, *Statistical Intervals: A Guide for Practitioners*, Wiley.
- B. Efron, R. Tibshirani, *An Introduction to the Bootstrap*, Chapman & Hall.
