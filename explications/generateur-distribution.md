# Concepts de base

## À quoi sert cet outil ?

Cet outil **fabrique des données au hasard** selon une loi de probabilité choisie. Il sert à :

- voir à quoi ressemble un échantillon réel tiré d'une loi connue ;
- comprendre qu'un histogramme ne ressemble **jamais parfaitement** à la courbe théorique ;
- préparer des données d'exercice, puis les télécharger.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Population** | Toutes les valeurs possibles, décrites par la loi de probabilité. |
| **Échantillon** | Les n valeurs tirées au hasard dans la population. |
| **Histogramme** | Graphique qui compte combien de valeurs tombent dans chaque classe (intervalle). |
| **Graine** | Nombre de départ du générateur aléatoire. La même graine donne toujours le même échantillon. |
| **Fluctuation d'échantillonnage** | Différence normale entre un échantillon et la population, due au hasard. |

## Un exemple simple

1. Choisissez la loi **Normale**, avec μ = 50 et σ = 2.
2. Tirez **n = 20** valeurs. L'histogramme est irrégulier. La moyenne de l'échantillon vaut peut-être 49,6 ou 50,5, et non exactement 50.
3. Tirez maintenant **n = 5 000** valeurs. L'histogramme suit de près la courbe. La moyenne est très proche de 50.
4. Cliquez sur **Nouveau tirage** plusieurs fois avec n = 20 : la forme change à chaque fois.

La leçon : **avec peu de données, le hasard est grand**. Il faut en tenir compte avant de conclure.

## Comment utiliser la page

1. Choisissez la loi et ses paramètres.
2. Choisissez la taille n de l'échantillon.
3. Gardez la même **graine** pour retrouver le même échantillon ; cliquez sur **Nouveau tirage** pour un autre échantillon.
4. Choisissez le nombre de décimales des valeurs.
5. Comparez l'histogramme et la courbe théorique, puis les statistiques de l'échantillon et celles de la loi.
6. Téléchargez les valeurs si vous en avez besoin.

## Erreurs fréquentes

- Croire qu'un histogramme irrégulier prouve que la loi n'est pas normale. Avec 20 à 30 valeurs, c'est normal.
- Comparer deux échantillons tirés avec des graines différentes et conclure à une différence réelle.

## Pour résumer

- Un échantillon est une image imparfaite de la population.
- Plus n est grand, plus l'image est fidèle.
- La graine rend un tirage reproductible.

# Pour aller plus loin

## 1. Génération de nombres pseudo-aléatoires

Un ordinateur ne produit pas de vrai hasard. Il utilise un algorithme déterministe dont la suite a les propriétés statistiques du hasard. La page utilise le générateur **PCG64** de NumPy (O'Neill, 2014) : période $2^{128}$, très bonnes propriétés statistiques. La graine initialise son état : même graine, même suite.

## 2. De l'uniforme à n'importe quelle loi

Le générateur fournit d'abord des valeurs uniformes $U \sim \mathcal U(0,1)$. Deux méthodes classiques produisent ensuite la loi voulue :

- **Méthode de l'inverse** : si $F$ est la fonction de répartition, $X = F^{-1}(U)$ suit la loi $F$. Exemple : $X = -\ln(1-U)/\lambda$ suit une loi exponentielle de taux $\lambda$.
- **Méthodes spécifiques** : transformation de Box-Muller ou algorithme « ziggurat » pour la loi normale ; méthode de rejet pour des lois sans inverse simple.

## 3. Écart attendu entre l'échantillon et la loi

Pour un échantillon de taille $n$ :

- la moyenne $\bar x$ s'écarte de $\mu$ d'environ $\sigma/\sqrt n$ (erreur type) ;
- l'écart-type $s$ s'écarte de $\sigma$ d'environ $\sigma/\sqrt{2(n-1)}$ pour une loi normale ;
- l'effectif d'une classe de probabilité $p_j$ suit une loi binomiale $\mathcal B(n, p_j)$, d'écart-type $\sqrt{np_j(1-p_j)}$.

Avec $n = 25$, l'écart-type estimé peut donc facilement s'écarter de 15 % de sa vraie valeur. C'est pourquoi les études de capabilité demandent au moins 100 valeurs.

## 4. Nombre de classes de l'histogramme

La forme de l'histogramme dépend aussi du nombre de classes. Règles usuelles : Sturges $k = 1 + \log_2 n$ ; Freedman-Diaconis, largeur $h = 2\,\mathrm{IQR}\,n^{-1/3}$, plus robuste aux valeurs extrêmes.

## 5. Usage en simulation

Tirer de nombreux échantillons permet d'estimer par simulation (méthode de **Monte-Carlo**) des grandeurs difficiles à calculer : distribution d'une statistique, puissance d'un test, propagation des tolérances dans un assemblage. La précision d'une probabilité estimée sur $N$ tirages vaut environ $\sqrt{p(1-p)/N}$.

## Références

- M. E. O'Neill, « PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms for Random Number Generation », 2014.
- L. Devroye, *Non-Uniform Random Variate Generation*, Springer, 1986.
- C. P. Robert, G. Casella, *Monte Carlo Statistical Methods*, Springer.
