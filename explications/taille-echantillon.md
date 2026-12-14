# Concepts de base

## À quoi sert cet outil ?

Cet outil répond à la question : **combien de mesures faut-il ?**

- Trop peu de mesures : les conclusions sont floues, ou fausses.
- Trop de mesures : on perd du temps et de l'argent.

La page propose deux calculs :

1. **Pour un intervalle de confiance** : combien de mesures pour estimer une moyenne ou une proportion avec une précision donnée ?
2. **Pour un test** : combien de mesures pour **détecter** un écart donné avec une bonne probabilité (la puissance) ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Marge d'erreur E** | Précision voulue : l'estimation sera à ± E de la vraie valeur. |
| **Écart-type σ** | Dispersion attendue, connue par une étude pilote ou l'historique. |
| **Écart à détecter δ** | Plus petite différence qui a de l'importance pour le métier. |
| **Puissance** | Probabilité de détecter l'écart δ s'il existe. Valeur habituelle : 80 % ou 90 %. |
| **α** | Risque de fausse alarme. Valeur habituelle : 5 %. |

## Exemple 1 : estimer une moyenne

On veut connaître le temps moyen de changement d'outil à ± 0,2 min près, avec 95 % de confiance. Une étude pilote donne σ ≈ 0,84 min.

n = (1,96 × 0,84 / 0,2)² = 67,8 → **68 mesures**.

## Exemple 2 : estimer une proportion

On veut estimer un taux de défectueux voisin de 10 % à ± 3 points, avec 95 % de confiance.

n = 1,96² × 0,10 × 0,90 / 0,03² = 384,2 → **385 pièces**.

Si on ne connaît pas du tout la proportion, on prend p = 0,5 (cas le plus défavorable) : n = 1 068.

## Exemple 3 : détecter un écart

On veut détecter un décalage de la moyenne de 0,5 σ, avec α = 5 % et une puissance de 90 %.

n ≈ ((1,96 + 1,28) / 0,5)² ≈ **42 mesures**.

## Les règles à retenir

- Pour diviser la marge d'erreur par 2, il faut **4 fois** plus de données.
- Plus l'écart à détecter est petit, plus il faut de données (n varie comme 1 / δ²).
- Pour les proportions, et surtout les proportions faibles, il faut beaucoup plus de données que pour des mesures.
- Arrondissez toujours **au-dessus**.

## Comment utiliser la page

1. Onglet **Pour un intervalle de confiance** : choisissez « une moyenne » ou « une proportion », puis saisissez σ (ou p), la marge E et le niveau de confiance.
2. Onglet **Pour un test sur une moyenne** : saisissez l'écart à détecter, σ, α et la puissance voulue. La page donne n et la courbe de puissance.

## Erreurs fréquentes

- Choisir l'écart à détecter après avoir vu les données.
- Sous-estimer σ : n sera trop petit. En cas de doute, prenez une valeur prudente.
- Oublier les pertes (mesures ratées, pièces perdues) : prévoyez 10 à 20 % de plus.

## Pour résumer

- La taille d'échantillon se décide **avant** de collecter les données.
- Elle dépend de la précision ou de l'écart voulu, de la dispersion et des risques acceptés.

# Pour aller plus loin

## 1. Pour un intervalle de confiance

**Moyenne** : on veut $z_{1-\alpha/2}\,\sigma/\sqrt n \le E$, d'où

$$n = \left\lceil\left(\frac{z_{1-\alpha/2}\,\sigma}{E}\right)^2\right\rceil.$$

Comme $\sigma$ sera estimé par $s$, la marge réelle utilise $t_{1-\alpha/2;\,n-1}$ : pour de petits $n$, on itère $n = (t_{1-\alpha/2;\,n-1}\,\sigma/E)^2$ jusqu'à stabilité.

**Proportion** : $n = \left\lceil z_{1-\alpha/2}^2\,p(1-p)/E^2\right\rceil$, maximal pour $p = 0{,}5$. Pour une population finie $N$ : $n' = \frac{n}{1 + (n-1)/N}$.

## 2. Pour un test sur une moyenne

Pour un test bilatéral au niveau α et une puissance $1-\beta$ contre un écart $\delta$ :

$$n = \left(\frac{(z_{1-\alpha/2}+z_{1-\beta})\,\sigma}{\delta}\right)^2.$$

Le calcul exact utilise la loi de Student non centrale de paramètre $\lambda = \delta\sqrt n/\sigma$ ; il ajoute en général 1 à 2 unités pour de petits $n$.

Pour deux groupes indépendants de même taille, la variance de la différence double : $n$ par groupe $= 2\left(\frac{(z_{1-\alpha/2}+z_{1-\beta})\sigma}{\delta}\right)^2$.

## 3. Courbe de puissance

$$\pi(\delta) = \Phi\!\left(\frac{\delta\sqrt n}{\sigma} - z_{1-\alpha/2}\right) + \Phi\!\left(-\frac{\delta\sqrt n}{\sigma} - z_{1-\alpha/2}\right).$$

Elle vaut α pour $\delta = 0$ et tend vers 1 quand $\delta$ ou $n$ augmente. La **courbe d'efficacité** $1-\pi(\delta)$ est l'outil classique des plans de contrôle.

## 4. Choix de l'écart à détecter

L'écart $\delta$ est une décision **métier**, pas statistique : le plus petit écart qui change une décision (coût, risque client, capabilité). Un $\delta$ trop petit conduit à des études coûteuses qui détectent des écarts sans importance.

## 5. Autres cas

Les formules existent pour la comparaison de proportions, de variances, l'ANOVA ($f$ de Cohen), la régression et les plans d'expériences. Pour les cas complexes, on estime la puissance par **simulation** (méthode de Monte-Carlo).

## Références

- J. Cohen, *Statistical Power Analysis for the Behavioral Sciences*, 2ᵉ éd., 1988.
- S.-C. Chow, J. Shao, H. Wang, *Sample Size Calculations in Clinical Research*, Chapman & Hall.
- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitres 8 et 9.
