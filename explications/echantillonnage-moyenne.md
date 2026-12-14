# Concepts de base

## À quoi sert cet outil ?

Cet outil montre une idée centrale de la statistique : **les moyennes varient moins que les valeurs individuelles, et elles suivent presque toujours une loi normale.** Ce résultat s'appelle le **théorème central limite**.

La page tire beaucoup d'échantillons dans une population, calcule la moyenne de chacun, puis trace l'histogramme de toutes ces moyennes.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Population** | L'ensemble de toutes les valeurs possibles (par exemple tous les temps de réparation). |
| **Échantillon de taille n** | n valeurs tirées au hasard dans la population. |
| **Moyenne d'échantillon x̄** | Moyenne des n valeurs d'un échantillon. Elle change d'un échantillon à l'autre. |
| **Distribution d'échantillonnage** | La loi suivie par x̄ quand on répète le tirage de nombreuses fois. |
| **Erreur type** | Écart-type de x̄ : il mesure de combien une moyenne d'échantillon s'écarte, en général, de la vraie moyenne. |

## Les trois résultats à retenir

1. **Centre** : en moyenne, x̄ vaut la vraie moyenne μ. Il n'y a pas de biais.
2. **Dispersion** : l'écart-type de x̄ vaut σ / √n. Avec 4 fois plus de données, l'erreur est **divisée par 2**.
3. **Forme** : quand n grandit, la loi de x̄ devient **normale**, même si la population ne l'est pas.

## Un exemple simple

Les temps de réparation suivent une loi exponentielle de moyenne 3 h. Cette loi est très asymétrique : beaucoup de réparations courtes, quelques réparations très longues.

- Avec **n = 1**, l'histogramme des « moyennes » est la loi exponentielle elle-même : très asymétrique.
- Avec **n = 5**, l'histogramme des moyennes est déjà plus symétrique, et plus étroit.
- Avec **n = 30**, il ressemble beaucoup à une courbe en cloche, centrée sur 3 h, d'écart-type 3 / √30 ≈ 0,55 h.

## Pourquoi c'est important

- Les cartes de contrôle **X̄** fonctionnent bien même si les pièces ne suivent pas une loi normale.
- Les tests sur une moyenne (test t) restent valides avec de grands échantillons.
- Pour gagner en précision, il faut **beaucoup** plus de données : la précision suit la racine carrée de n.

## Comment utiliser la page

1. Choisissez la loi de la **population** et ses paramètres. Essayez une loi asymétrique (exponentielle, log-normale).
2. Choisissez la taille **n** de chaque échantillon et le **nombre d'échantillons** tirés.
3. Comparez l'histogramme des moyennes et la courbe normale théorique.
4. Lisez l'asymétrie affichée : elle se rapproche de 0 quand n augmente.
5. Augmentez n progressivement et observez la forme et la largeur de l'histogramme.

## Erreurs fréquentes

- Croire que le théorème rend **les données individuelles** normales. Il ne concerne que les **moyennes**.
- Croire que n = 30 suffit toujours. Pour une loi très asymétrique, il faut parfois beaucoup plus.
- Confondre l'écart-type des données (σ) et l'erreur type de la moyenne (σ / √n).

## Pour résumer

- x̄ est centrée sur μ, avec un écart-type σ / √n.
- La loi de x̄ devient normale quand n grandit.
- Ce résultat justifie la plupart des intervalles de confiance et des tests sur les moyennes.

# Pour aller plus loin

## 1. Moments de la moyenne

Si $X_1,\dots,X_n$ sont indépendantes, de même loi, de moyenne $\mu$ et de variance $\sigma^2$ :

$$E[\bar X] = \mu, \qquad \operatorname{Var}(\bar X) = \frac{1}{n^2}\sum_{i=1}^n \operatorname{Var}(X_i) = \frac{\sigma^2}{n}.$$

Ce résultat repose sur l'**indépendance**. Si les observations sont corrélées (coefficient $\rho$ entre observations successives d'un procédé), la variance de la moyenne devient approximativement $\frac{\sigma^2}{n}\cdot\frac{1+\rho}{1-\rho}$ pour un processus autorégressif d'ordre 1 : la précision réelle est plus faible que prévu.

## 2. Théorème central limite (Lindeberg-Lévy)

Si les $X_i$ sont indépendantes, de même loi, de variance finie $\sigma^2$ :

$$\frac{\bar X_n - \mu}{\sigma/\sqrt n} \xrightarrow[n\to\infty]{\mathcal L} \mathcal N(0,1).$$

La vitesse de convergence dépend de la forme de la population. Le théorème de **Berry-Esseen** la borne :

$$\sup_x \left| P\!\left(\frac{\bar X_n-\mu}{\sigma/\sqrt n} \le x\right) - \Phi(x)\right| \le \frac{C\,\rho_3}{\sigma^3\sqrt n}, \qquad \rho_3 = E|X-\mu|^3, \quad C < 0{,}48.$$

L'asymétrie de $\bar X$ vaut celle de la population divisée par $\sqrt n$ : pour une loi exponentielle (asymétrie 2), il faut $n \approx 100$ pour obtenir une asymétrie de 0,2.

## 3. Cas où le théorème ne s'applique pas

- **Variance infinie** : pour une loi de Cauchy, la moyenne de $n$ valeurs a exactement la même loi qu'une seule valeur. Moyenner n'apporte rien.
- **Dépendance forte** entre observations.
- **Mélange de populations** (deux machines, deux réglages) : la moyenne converge, mais elle décrit un procédé qui n'existe pas physiquement.

## 4. Loi des grands nombres

La loi forte des grands nombres affirme que $\bar X_n \to \mu$ presque sûrement. Le théorème central limite précise la vitesse : l'écart est de l'ordre de $\sigma/\sqrt n$. Ce « $\sqrt n$ » explique le coût élevé de la précision en statistique.

## 5. Conséquences pratiques

- Intervalle de confiance d'une moyenne : $\bar x \pm t_{1-\alpha/2;\,n-1}\,s/\sqrt n$.
- Limites de la carte $\bar X$ : $\bar{\bar x} \pm 3\hat\sigma/\sqrt n$.
- Taille d'échantillon pour une précision $E$ : $n = (z_{1-\alpha/2}\,\sigma/E)^2$.

## Références

- W. Feller, *An Introduction to Probability Theory and Its Applications*, vol. 2, Wiley.
- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitre 7.
- A. C. Berry (1941), C.-G. Esseen (1942) : vitesse de convergence dans le théorème central limite.
