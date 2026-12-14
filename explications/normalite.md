# Concepts de base

## À quoi sert cet outil ?

Beaucoup de méthodes du site supposent que les données suivent une **loi normale** (la courbe en cloche) : capabilité classique, test t, ANOVA, intervalle d'une variance, carte I-MR… Cet outil vérifie si cette hypothèse est raisonnable.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Loi normale** | Loi symétrique en cloche, définie par sa moyenne μ et son écart-type σ. |
| **Test de Shapiro-Wilk** | Test de normalité très puissant, surtout pour les petits et moyens échantillons. |
| **Test d'Anderson-Darling** | Test de normalité sensible aux écarts dans les queues de la distribution. |
| **Droite de Henry** | Graphique où des données normales forment une ligne droite. |
| **Asymétrie, aplatissement** | Indicateurs de forme ; tous deux proches de 0 pour une loi normale. |

## La logique du test

- H₀ : les données viennent d'une loi normale.
- Hₐ : elles n'en viennent pas.
- **p ≤ α** : on rejette la normalité.
- **p > α** : on n'a pas de raison de la rejeter. Cela ne **prouve** pas que la loi est normale.

## La droite de Henry

On place chaque valeur face à la valeur qu'elle aurait **si la loi était normale**.

- Les points suivent une **droite** : la loi normale convient.
- Les points forment une **courbe en S** : les queues sont plus courtes ou plus longues que celles d'une loi normale.
- Les points forment un **arc** : la distribution est asymétrique.
- Un **escalier** : les valeurs sont arrondies (résolution de l'instrument).
- Un point **isolé** aux extrémités : une valeur atypique.

## Un exemple simple

Temps de réparation de 80 interventions :

- Shapiro-Wilk : p < 0,001. La normalité est rejetée.
- La droite de Henry forme un arc vers le haut : longue queue à droite.
- Asymétrie : +1,3.
- Conclusion : n'utilisez pas la capabilité classique. Utilisez la page **Identifier la distribution**.

## Comment utiliser la page

1. Choisissez les données et la colonne.
2. Choisissez α.
3. Lisez les deux tests et le message.
4. Regardez l'histogramme avec la courbe normale, et le graphique de probabilité.
5. Ouvrez la **droite de Henry** (méthode du cours) si vous voulez la construction pas à pas.

## Ce que la taille de l'échantillon change

- **Peu de données** (moins de 20) : les tests manquent de puissance. Ils rejettent rarement la normalité, même si elle est fausse. Regardez surtout le graphique.
- **Beaucoup de données** (plusieurs centaines) : les tests rejettent la normalité pour de très petits écarts, sans conséquence pratique. Regardez surtout si l'écart est grand.

## Que faire si les données ne sont pas normales ?

1. Cherchez une cause : mélange de deux populations, valeurs atypiques, dérive dans le temps, arrondi.
2. Si la forme est naturellement asymétrique, utilisez une loi adaptée (page **Identifier la distribution**) ou une transformation (logarithme).
3. Pour comparer des groupes, utilisez un test non paramétrique, ou comptez sur le théorème central limite si les échantillons sont grands.

## Pour résumer

- Un test de normalité ne prouve jamais la normalité ; il peut seulement la rejeter.
- Le graphique est aussi important que la p-value.
- Une non-normalité a souvent une cause physique : cherchez-la.

# Pour aller plus loin

## 1. Test de Shapiro-Wilk (1965)

$$W = \frac{\left(\sum_{i=1}^n a_i\,x_{(i)}\right)^2}{\sum_{i=1}^n (x_i-\bar x)^2},$$

où $x_{(i)}$ sont les valeurs triées et les coefficients $a_i$ dérivent des espérances et covariances des statistiques d'ordre d'une loi normale. $W$ est le carré d'une corrélation entre les données triées et les quantiles normaux attendus : $W$ proche de 1 indique la normalité. La page utilise l'algorithme de Royston (valable jusqu'à 5 000 valeurs).

## 2. Test d'Anderson-Darling (1952)

Il mesure l'écart entre la fonction de répartition empirique $F_n$ et la loi normale ajustée $F$, avec un poids qui accentue les queues :

$$A^2 = n\int_{-\infty}^{\infty}\frac{(F_n(x)-F(x))^2}{F(x)(1-F(x))}\,dF(x) = -n - \frac1n\sum_{i=1}^n(2i-1)\left[\ln F(x_{(i)}) + \ln(1-F(x_{(n+1-i)}))\right].$$

Quand $\mu$ et $\sigma$ sont estimés, on utilise la statistique corrigée $A^{*2} = A^2(1 + 0{,}75/n + 2{,}25/n^2)$ et des valeurs critiques spécifiques (Stephens, 1974).

## 3. Droite de Henry et graphique de probabilité normale

On associe à la $i$-ème valeur triée une fréquence cumulée $F_i$, puis le quantile normal $z_i = \Phi^{-1}(F_i)$. Si $X \sim \mathcal N(\mu,\sigma^2)$, alors $x_{(i)} \approx \mu + \sigma z_i$ : les points sont alignés, de pente $\sigma$ et d'ordonnée $\mu$. La page utilise la formule de Blom $F_i = \frac{i-0{,}375}{n+0{,}25}$, proche des espérances des statistiques d'ordre normales. D'autres conventions existent : $(i-0{,}5)/n$ (Hazen), $i/(n+1)$ (Weibull).

## 4. Puissance comparée

Les études de simulation (Razali et Wah, 2011) classent, à taille égale : Shapiro-Wilk ≥ Anderson-Darling > Lilliefors > Kolmogorov-Smirnov. Le test de Kolmogorov-Smirnov avec paramètres estimés sans correction est à éviter : il est beaucoup trop permissif.

## 5. Indicateurs de forme et test de Jarque-Bera

Pour une loi normale, $g_1 \approx \mathcal N(0, 6/n)$ et $g_2 \approx \mathcal N(0, 24/n)$ ; $JB = \frac n6\left(g_1^2 + \frac{g_2^2}{4}\right) \sim \chi^2_2$ asymptotiquement. Ce test est surtout utile pour de grands échantillons.

## Références

- S. S. Shapiro, M. B. Wilk, « An analysis of variance test for normality », *Biometrika*, 52 (1965).
- T. W. Anderson, D. A. Darling, « Asymptotic theory of certain goodness-of-fit criteria », *Annals of Math. Statistics*, 23 (1952).
- M. A. Stephens, « EDF statistics for goodness of fit and some comparisons », *JASA*, 69 (1974).
- N. M. Razali, Y. B. Wah, « Power comparisons of Shapiro-Wilk, Kolmogorov-Smirnov, Lilliefors and Anderson-Darling tests », *J. of Statistical Modeling and Analytics*, 2 (2011).
