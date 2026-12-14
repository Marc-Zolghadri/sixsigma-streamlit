# Concepts de base

## À quoi sert cet outil ?

Cet outil fait deux choses pour **la dispersion d'un seul groupe** :

1. Il donne un **intervalle de confiance** de l'écart-type (et de la variance) : la plage de valeurs plausibles pour la vraie dispersion.
2. Il **teste** si l'écart-type est égal à une valeur cible σ₀ (par exemple : « l'écart-type est-il inférieur à 0,003 mm ? »).

## Pourquoi c'est utile

- Pour vérifier qu'une machine respecte une exigence de dispersion (σ maximum pour obtenir Cp ≥ 1,33).
- Pour savoir avec quelle précision on connaît l'écart-type, avant de calculer une capabilité.

## Un exemple simple

Une tolérance de 0,020 mm et un objectif Cp ≥ 1,33 imposent σ ≤ 0,020 / (6 × 1,33) = 0,0025 mm.

On mesure 30 pièces : s = 0,0022 mm.

- IC à 95 % de σ : environ [0,0018 ; 0,0030] mm.
- La borne haute dépasse 0,0025 : on **ne peut pas** encore garantir l'objectif, même si s est inférieur à 0,0025.
- Il faut plus de données, ou une dispersion plus faible.

## Ce qu'il faut savoir sur l'écart-type estimé

L'écart-type est **beaucoup moins précis** que la moyenne. Avec 30 valeurs, l'intervalle à 95 % va d'environ −20 % à +34 % autour de s. Avec 10 valeurs, il va de −31 % à +83 %.

## Comment utiliser la page

1. Saisissez les données, ou seulement n et s.
2. Choisissez le niveau de confiance. L'intervalle s'affiche pour σ² et pour σ.
3. Pour faire un test, cochez « Tester une valeur cible σ₀ », saisissez σ₀ et choisissez H₁.
4. Vérifiez la normalité des données : cette méthode en dépend fortement.

## Pour résumer

- L'intervalle de σ est large, surtout avec peu de données.
- Le test compare s à une valeur cible.
- La méthode suppose des données normales.

# Pour aller plus loin

## 1. Loi de la variance d'échantillon

Pour des données i.i.d. $\mathcal N(\mu,\sigma^2)$ :

$$\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}.$$

## 2. Intervalle de confiance

$$\left[\frac{(n-1)s^2}{\chi^2_{1-\alpha/2;\,n-1}} ;\ \frac{(n-1)s^2}{\chi^2_{\alpha/2;\,n-1}}\right] \text{ pour } \sigma^2,$$

et la racine carrée des bornes pour $\sigma$. L'intervalle n'est pas symétrique autour de $s$, car la loi du $\chi^2$ est asymétrique.

Largeurs relatives de l'IC à 95 % de σ (bornes divisées par $s$) :

| $n$ | 10 | 30 | 50 | 100 |
|---|---|---|---|---|
| Borne basse | 0,69 | 0,80 | 0,84 | 0,88 |
| Borne haute | 1,83 | 1,34 | 1,25 | 1,16 |

## 3. Test

Sous $H_0 : \sigma = \sigma_0$, $\chi^2 = (n-1)s^2/\sigma_0^2 \sim \chi^2_{n-1}$. Pour $H_1 : \sigma > \sigma_0$, la p-value vaut $P(\chi^2_{n-1} \ge \chi^2_{obs})$.

## 4. Sensibilité à la non-normalité

Plus encore que la comparaison de deux variances, cette méthode dépend du kurtosis : $\operatorname{Var}(S^2) \approx \frac{\sigma^4}{n}(\kappa - 1)$ asymptotiquement. Avec une loi à queues épaisses, l'intervalle est trop étroit. Alternatives : intervalle bootstrap, ou méthode de Bonett (2006), qui ajuste l'intervalle avec le kurtosis estimé.

## 5. Lien avec la capabilité

Une borne supérieure de confiance $\sigma_{sup}$ donne une borne inférieure de confiance de $C_p$ : $C_{p,inf} = \frac{LSS-LSI}{6\sigma_{sup}}$.

## Références

- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitre 8.
- D. G. Bonett, « Approximate confidence interval for standard deviation of nonnormal distributions », *Computational Statistics & Data Analysis*, 50 (2006).
