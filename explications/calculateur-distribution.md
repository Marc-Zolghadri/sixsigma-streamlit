# Concepts de base

## À quoi sert cet outil ?

Cet outil calcule une **probabilité** ou une **valeur limite** pour une loi de probabilité connue. Il remplace les tables statistiques des livres.

Exemples de questions :

- Les diamètres suivent une loi normale de moyenne 25,000 mm et d'écart-type 0,004 mm. **Quel pourcentage** de pièces dépasse 25,010 mm ?
- Quel temps de réparation est dépassé dans seulement **5 %** des cas ?
- Un lot contient en moyenne 2 défauts. Quelle est la probabilité d'avoir **0 défaut** ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Variable aléatoire X** | Grandeur dont la valeur change d'une pièce à l'autre (diamètre, temps, nombre de défauts). |
| **Loi de probabilité** | Modèle qui dit quelles valeurs X peut prendre et avec quelle fréquence. |
| **Paramètres** | Nombres qui fixent la loi : par exemple la moyenne μ et l'écart-type σ pour la loi normale. |
| **Probabilité** | Nombre entre 0 et 1 (ou entre 0 et 100 %) : la proportion de cas attendus. |
| **Quantile** | Valeur x telle qu'une proportion donnée des valeurs est en dessous de x. La médiane est le quantile 50 %. |
| **Loi continue** | X peut prendre toutes les valeurs d'un intervalle (une longueur, un temps). |
| **Loi discrète** | X prend des valeurs entières (un nombre de défauts, de pièces défectueuses). |

## Quelle loi choisir ?

| Loi | Usage typique |
|---|---|
| **Normale** | Mesures dimensionnelles, poids, erreurs de mesure : courbe en cloche symétrique. |
| **Exponentielle** | Temps entre deux pannes quand le taux de panne est constant. |
| **Weibull** | Durée de vie, temps de réparation, usure. Très souple. |
| **Log-normale** | Grandeurs positives et asymétriques (rugosité, temps de cycle, concentrations). |
| **Uniforme** | Toutes les valeurs d'un intervalle sont également probables (erreur d'arrondi). |
| **Binomiale** | Nombre de pièces défectueuses dans un échantillon de n pièces. |
| **Poisson** | Nombre de défauts sur une surface, nombre d'appels par heure. |
| **Student, khi-deux, Fisher** | Lois des statistiques de test (moyennes, variances, rapports de variances). |

## Les calculs proposés

| Calcul | Question |
|---|---|
| **P(X ≤ x)** | Quelle proportion de valeurs est inférieure ou égale à x ? |
| **P(X ≥ x)** | Quelle proportion de valeurs est supérieure ou égale à x ? |
| **P(a ≤ X ≤ b)** | Quelle proportion de valeurs est entre a et b (par exemple dans la tolérance) ? |
| **P(X ≤ a ou X ≥ b)** | Quelle proportion de valeurs est hors de l'intervalle (par exemple hors tolérance) ? |
| **Quantile** | Quelle valeur x laisse une proportion p de valeurs en dessous ? |
| **Intervalle central** | Entre quelles valeurs se trouvent p % des valeurs, centrées autour du milieu ? |

## Un exemple simple

Les diamètres suivent une loi normale, μ = 25,002 mm, σ = 0,004 mm. La tolérance est 24,990 – 25,010 mm.

1. Choisissez la loi **Normale**, avec μ = 25,002 et σ = 0,004.
2. Choisissez **P(X ≤ a ou X ≥ b)**, avec a = 24,990 et b = 25,010.
3. Le résultat est environ **2,4 %** : 2,3 % au-dessus de 25,010 et 0,13 % au-dessous de 24,990.
4. Le graphique colore la zone correspondante sous la courbe.

## Comment utiliser la page

1. Choisissez la loi et saisissez ses paramètres. La légende sous la loi rappelle son usage.
2. Choisissez le type de calcul.
3. Saisissez x, a et b, ou la probabilité p.
4. Lisez le résultat dans l'encadré. La zone colorée du graphique représente la probabilité calculée.

## Comment lire le graphique

- Pour une loi continue, la **surface** sous la courbe vaut 1 (100 %). La surface colorée est la probabilité demandée.
- Pour une loi discrète, chaque barre est la probabilité d'une valeur entière. La somme des barres colorées est la probabilité demandée.

## Erreurs fréquentes

- Confondre **écart-type** et **variance** (la variance est l'écart-type au carré).
- Pour une loi discrète, oublier que P(X ≤ 3) **inclut** la valeur 3, alors que P(X < 3) ne l'inclut pas.
- Utiliser la loi normale pour une grandeur très asymétrique (temps, rugosité) : le risque dans la queue est alors mal estimé.

## Pour résumer

- Une loi de probabilité est un modèle de la variation.
- Ses paramètres résument la position et la dispersion.
- Une probabilité est une surface sous la courbe ; un quantile est la valeur qui coupe cette surface.

# Pour aller plus loin

## 1. Fonctions associées à une loi

Pour une variable continue $X$ de densité $f$ :

- **Fonction de répartition** : $F(x) = P(X \le x) = \int_{-\infty}^{x} f(t)\,dt$.
- **Fonction de survie** : $S(x) = P(X > x) = 1 - F(x)$.
- **Fonction quantile** : $Q(p) = F^{-1}(p) = \inf\{x : F(x) \ge p\}$.
- $P(a \le X \le b) = F(b) - F(a)$.

Pour une variable discrète de fonction de masse $p(k) = P(X=k)$, $F(x) = \sum_{k \le x} p(k)$. Les inégalités larges et strictes diffèrent : $P(X \ge k) = 1 - F(k-1)$. Le quantile discret est la plus petite valeur $k$ telle que $F(k) \ge p$.

## 2. Formulaire des lois proposées

| Loi | Densité ou masse | Moyenne | Variance |
|---|---|---|---|
| Normale $\mathcal N(\mu,\sigma^2)$ | $\frac{1}{\sigma\sqrt{2\pi}}e^{-\frac{(x-\mu)^2}{2\sigma^2}}$ | $\mu$ | $\sigma^2$ |
| Exponentielle (taux $\lambda$) | $\lambda e^{-\lambda x}$, $x \ge 0$ | $1/\lambda$ | $1/\lambda^2$ |
| Weibull (forme $\beta$, échelle $\eta$) | $\frac{\beta}{\eta}\left(\frac{x}{\eta}\right)^{\beta-1}e^{-(x/\eta)^\beta}$ | $\eta\,\Gamma(1+1/\beta)$ | $\eta^2[\Gamma(1+2/\beta)-\Gamma^2(1+1/\beta)]$ |
| Log-normale ($\ln X \sim \mathcal N(\mu,\sigma^2)$) | $\frac{1}{x\sigma\sqrt{2\pi}}e^{-\frac{(\ln x-\mu)^2}{2\sigma^2}}$ | $e^{\mu+\sigma^2/2}$ | $(e^{\sigma^2}-1)e^{2\mu+\sigma^2}$ |
| Uniforme $[a,b]$ | $\frac{1}{b-a}$ | $\frac{a+b}{2}$ | $\frac{(b-a)^2}{12}$ |
| Binomiale $\mathcal B(n,p)$ | $\binom{n}{k}p^k(1-p)^{n-k}$ | $np$ | $np(1-p)$ |
| Poisson $\mathcal P(\lambda)$ | $e^{-\lambda}\frac{\lambda^k}{k!}$ | $\lambda$ | $\lambda$ |

Lois d'échantillonnage (pour des données normales) :

- $\chi^2_\nu$ : somme des carrés de $\nu$ normales centrées réduites indépendantes ; $\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}$.
- $t_\nu = \frac{Z}{\sqrt{\chi^2_\nu/\nu}}$ ; $\frac{\bar X-\mu}{S/\sqrt n} \sim t_{n-1}$. Quand $\nu \to \infty$, $t_\nu \to \mathcal N(0,1)$.
- $F_{\nu_1,\nu_2} = \frac{\chi^2_{\nu_1}/\nu_1}{\chi^2_{\nu_2}/\nu_2}$ ; $\frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2} \sim F_{n_1-1,\,n_2-1}$.

## 3. Interprétation physique de quelques lois

- **Normale** : le théorème central limite explique sa fréquence. Une grandeur qui résulte de la somme de nombreux petits effets indépendants tend vers une loi normale.
- **Log-normale** : produit de nombreux petits effets multiplicatifs (son logarithme est une somme).
- **Exponentielle** : « absence de mémoire » : $P(X > s+t \mid X > s) = P(X>t)$. Le taux de défaillance $h(t) = f(t)/S(t)$ est constant.
- **Weibull** : taux de défaillance $h(t) = \frac{\beta}{\eta}(t/\eta)^{\beta-1}$ décroissant ($\beta<1$, défauts de jeunesse), constant ($\beta = 1$, exponentielle) ou croissant ($\beta>1$, usure). C'est aussi la loi limite du minimum de nombreuses variables (théorie du maillon le plus faible).
- **Poisson** : limite de la binomiale quand $n$ est grand et $p$ petit avec $np = \lambda$ ; nombre d'événements rares indépendants dans un intervalle.

## 4. Approximations utiles

- Binomiale vers normale si $np \ge 10$ et $n(1-p) \ge 10$, avec correction de continuité : $P(X \le k) \approx \Phi\left(\frac{k+0{,}5-np}{\sqrt{np(1-p)}}\right)$.
- Poisson vers normale si $\lambda \ge 10$ environ.
- Repères de la loi normale : 68,27 % des valeurs dans $\mu \pm \sigma$, 95,45 % dans $\mu \pm 2\sigma$, 99,73 % dans $\mu \pm 3\sigma$ ; $z_{0,975} = 1{,}960$, $z_{0,995} = 2{,}576$.

## 5. Calcul numérique

La page utilise les fonctions `cdf`, `sf` et `ppf` de la bibliothèque SciPy. La fonction de survie `sf` est calculée directement, et non comme $1-F(x)$ : on garde ainsi une bonne précision pour les très petites probabilités (queues de distribution, PPM).

## Références

- A. M. Mood, F. A. Graybill, D. C. Boes, *Introduction to the Theory of Statistics*, McGraw-Hill.
- N. L. Johnson, S. Kotz, N. Balakrishnan, *Continuous Univariate Distributions*, Wiley.
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, section 1.3.6 « Probability Distributions ».
