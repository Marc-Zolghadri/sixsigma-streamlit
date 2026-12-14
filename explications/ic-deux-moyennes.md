# Concepts de base

## À quoi sert cet outil ?

Cet outil estime **de combien deux moyennes diffèrent**, avec une plage de valeurs plausibles. Exemple : « l'équipe de nuit produit des diamètres plus grands de 0,001 à 0,007 mm que l'équipe du matin, avec 95 % de confiance ».

Il complète le **test de deux moyennes** : le test dit **s'il y a** une différence ; l'intervalle dit **de combien**.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Différence des moyennes** | x̄₁ − x̄₂ : écart observé entre les deux groupes. |
| **Intervalle de confiance de la différence** | Plage de valeurs plausibles pour la vraie différence μ₁ − μ₂. |
| **Échantillons indépendants** | Les deux groupes contiennent des objets différents. |
| **Données appariées** | Les mêmes objets sont mesurés deux fois (avant / après, deux instruments). |

## Comment lire l'intervalle

| L'intervalle… | Conclusion |
|---|---|
| contient 0 | La différence n'est pas démontrée. |
| est entièrement au-dessus de 0 | Le groupe 1 a une moyenne plus grande. |
| est entièrement au-dessous de 0 | Le groupe 1 a une moyenne plus petite. |

Regardez aussi les **valeurs** des bornes : sont-elles importantes pour le métier ?

## Un exemple simple

Avant / après une amélioration, on mesure le temps de réglage sur 15 réglages chacun.

- Avant : moyenne 24 min. Après : moyenne 17 min. Différence : 7 min.
- IC à 95 % de la différence : [4,5 ; 9,5] min.
- 0 n'est pas dans l'intervalle : le gain est démontré. Il est probablement entre 4,5 et 9,5 min par réglage.

## Comment utiliser la page

1. Choisissez le plan : échantillons indépendants ou données appariées.
2. Choisissez la saisie : données ou statistiques résumées.
3. Pour des groupes indépendants, choisissez Welch (variances inégales, recommandé) ou Student (variances égales).
4. Choisissez le niveau de confiance et le type d'intervalle (bilatéral ou une borne).
5. Lisez l'intervalle et le graphique.

## Erreurs fréquentes

- Comparer deux intervalles séparés (un par groupe) au lieu de calculer l'intervalle **de la différence**. Deux intervalles qui se chevauchent peuvent quand même correspondre à une différence significative.
- Traiter des données appariées comme indépendantes : l'intervalle devient bien trop large.

## Pour résumer

- L'intervalle de la différence donne l'ampleur de l'effet.
- S'il exclut 0, la différence est significative.
- Le plan (indépendant ou apparié) change complètement le calcul.

# Pour aller plus loin

## 1. Formules

**Indépendants, Welch** :

$$(\bar x_1-\bar x_2) \pm t_{1-\alpha/2;\,\nu}\sqrt{\frac{s_1^2}{n_1}+\frac{s_2^2}{n_2}}, \qquad \nu = \frac{\left(\frac{s_1^2}{n_1}+\frac{s_2^2}{n_2}\right)^2}{\frac{(s_1^2/n_1)^2}{n_1-1}+\frac{(s_2^2/n_2)^2}{n_2-1}}.$$

**Indépendants, variances égales** :

$$(\bar x_1-\bar x_2) \pm t_{1-\alpha/2;\,n_1+n_2-2}\; s_p\sqrt{\frac1{n_1}+\frac1{n_2}}, \qquad s_p^2 = \frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}.$$

**Appariés** : avec $d_i = x_{1i}-x_{2i}$, $\bar d \pm t_{1-\alpha/2;\,n-1}\,s_d/\sqrt n$.

## 2. Pourquoi deux intervalles qui se chevauchent ne suffisent pas

Avec deux erreurs types égales $e$, deux IC à 95 % individuels se touchent quand $\bar x_1-\bar x_2 = 2 \times 1{,}96\,e$, alors que la différence est significative dès $1{,}96\sqrt 2\,e \approx 2{,}77\,e$. Des intervalles qui se chevauchent légèrement peuvent donc correspondre à une différence significative. Inversement, des intervalles disjoints impliquent toujours une différence significative (test bilatéral à 5 %).

## 3. Gain de l'appariement

$\operatorname{Var}(\bar D) = \frac{\sigma_1^2+\sigma_2^2-2\rho\sigma_1\sigma_2}{n}$. Avec $\sigma_1 = \sigma_2 = \sigma$ et une corrélation $\rho$ entre les deux mesures d'un même objet, la largeur de l'intervalle est multipliée par $\sqrt{1-\rho}$ par rapport au plan indépendant de même taille. Pour $\rho = 0{,}9$, l'intervalle est trois fois plus étroit.

## 4. Taille d'effet standardisée

$d = (\bar x_1-\bar x_2)/s_p$ (Cohen). Repères usuels : 0,2 petit, 0,5 moyen, 0,8 grand. En milieu industriel, on préfère comparer la différence à la tolérance : un écart égal à 10 % de l'intervalle de tolérance dégrade sensiblement le $C_{pk}$.

## Références

- G. Cumming, S. Finch, « Inference by eye: confidence intervals and how to read pictures of data », *American Psychologist*, 60 (2005).
- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitre 10.
