# Concepts de base

## À quoi sert cet outil ?

Cet outil répond à une question simple : **deux groupes ont-ils la même moyenne ?**

Exemples :

- L'équipe de nuit produit-elle des pièces plus grandes que l'équipe de jour ?
- Le nouveau fournisseur livre-t-il un acier plus dur que l'ancien ?
- Le temps de réglage est-il plus court **après** la formation qu'**avant** ?

Deux moyennes calculées sur des échantillons sont presque toujours un peu différentes, même si rien n'a changé. Le test dit si l'écart observé est **assez grand** pour ne pas venir du hasard.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Échantillon** | Les pièces que vous avez mesurées. Elles représentent une population plus grande. |
| **Hypothèse nulle H₀** | « Il n'y a pas de différence » : les deux moyennes réelles sont égales. |
| **Hypothèse alternative H₁** | « Il y a une différence » (ou « le groupe 1 est plus grand », ou « plus petit »). |
| **p-value** | Probabilité d'obtenir un écart au moins aussi grand que celui observé **si H₀ est vraie**. |
| **Seuil α** | Risque que vous acceptez de conclure à tort à une différence. Valeur habituelle : 0,05 (5 %). |
| **Intervalle de confiance (IC)** | Plage de valeurs plausibles pour la vraie différence des moyennes. |

## Le raisonnement du test

Le test fonctionne comme un tribunal.

1. On suppose que l'accusé est innocent : **H₀, pas de différence**.
2. On regarde les preuves : l'écart entre les deux moyennes, comparé à la dispersion des données.
3. Si les preuves sont très improbables avec l'innocence (p-value ≤ α), on **rejette H₀** : la différence est **significative**.
4. Sinon, on **ne rejette pas H₀**. Attention : cela ne prouve pas l'innocence. Les preuves sont seulement insuffisantes.

## Indépendants ou appariés ? Le choix le plus important

| Plan | Quand l'utiliser | Exemple |
|---|---|---|
| **Échantillons indépendants** | Les deux groupes contiennent des **objets différents**. | 30 pièces de l'équipe de jour, 30 autres pièces de l'équipe de nuit. |
| **Données appariées** | Les **mêmes objets** sont mesurés deux fois. | Les mêmes 20 pièces mesurées avec l'ancien puis le nouveau comparateur. |

Avec des données appariées, le test travaille sur les **différences** pièce par pièce. Il élimine la variation entre pièces. Il est donc beaucoup plus sensible. Utiliser un test indépendant sur des données appariées peut cacher une vraie différence.

## Welch ou Student ?

Pour des échantillons indépendants, la page propose deux versions :

- **Welch (recommandé)** : il ne suppose pas que les deux groupes ont la même dispersion. Il est presque toujours le bon choix.
- **Student (variances égales)** : il suppose la même dispersion dans les deux groupes. Utilisez-le seulement si vous avez une bonne raison.

## Un exemple simple

On mesure 30 pièces de l'équipe du matin et 30 pièces de l'équipe de nuit.

- Matin : moyenne 92,0028 mm. Nuit : moyenne 92,0067 mm. Écart : 0,0039 mm.
- Les deux groupes ont un écart-type voisin de 0,0055 mm.
- Le test de Welch donne une p-value de 0,007.
- 0,007 est plus petit que 0,05 : on **rejette H₀**. L'équipe de nuit produit des pièces plus grandes, en moyenne.
- L'intervalle de confiance de l'écart va de 0,0011 à 0,0066 mm. L'écart réel est donc probablement entre 1 et 7 microns.

## Comment utiliser la page

1. Choisissez le plan : **échantillons indépendants** ou **données appariées**.
2. Choisissez la saisie : **données** (vos mesures) ou **résumé** (moyennes, écarts-types et effectifs déjà calculés).
3. Avec des données, indiquez où sont les deux groupes : deux colonnes, ou une colonne de valeurs et une colonne de groupe (« empilées »).
4. Choisissez H₁ : « différentes », « groupe 1 plus grand » ou « groupe 1 plus petit ».
5. Choisissez α et, pour des groupes indépendants, Welch ou Student.
6. Lisez la décision, la p-value et l'intervalle de confiance. Regardez les graphiques.

## Comment lire les résultats

- **p-value ≤ α** : la différence est statistiquement significative.
- **p-value > α** : les données ne permettent pas de conclure à une différence.
- **Intervalle de confiance** : s'il ne contient pas 0, la différence est significative (pour un test bilatéral). Sa largeur montre la **précision** de l'estimation.
- Demandez-vous toujours si l'écart est **important pour le métier**. Un écart de 0,0001 mm peut être significatif avec beaucoup de données, mais sans importance pour le client.

## Les conditions à respecter

- Les mesures sont **indépendantes** les unes des autres (sauf l'appariement voulu).
- Chaque groupe suit à peu près une **loi normale**, ou contient au moins 30 valeurs environ. Vérifiez avec la page **Test de normalité** ou un histogramme.
- Pas de valeur aberrante non expliquée.
- Si la normalité est très douteuse avec peu de données, utilisez le test non paramétrique proposé par la page (Mann-Whitney ou Wilcoxon).

## Erreurs fréquentes

- Choisir un test indépendant pour des données appariées (ou l'inverse).
- Dire « p > 0,05, donc les moyennes sont égales ». On peut seulement dire « pas de différence démontrée ».
- Choisir H₁ unilatérale **après** avoir regardé les données pour obtenir une p-value plus petite.
- Faire beaucoup de tests deux à deux sur plus de deux groupes : utilisez plutôt l'**ANOVA**.

## Pour résumer

- Le test compare l'écart des moyennes au « bruit » des données.
- Le choix **indépendant / apparié** est décisif.
- Une p-value petite indique une différence probable ; l'intervalle de confiance dit **de combien**.

# Pour aller plus loin

## 1. Modèle

On observe $x_{1,1},\dots,x_{1,n_1}$ et $x_{2,1},\dots,x_{2,n_2}$, issus de deux populations de moyennes $\mu_1, \mu_2$ et d'écarts-types $\sigma_1, \sigma_2$. On teste

$$H_0 : \mu_1 - \mu_2 = \Delta_0 \quad\text{contre}\quad H_1 : \mu_1-\mu_2 \ne \Delta_0 \ \ (\text{ou } >,\ <),$$

le plus souvent avec $\Delta_0 = 0$.

## 2. Test de Welch (variances inégales)

$$t = \frac{(\bar x_1 - \bar x_2) - \Delta_0}{\sqrt{\dfrac{s_1^2}{n_1} + \dfrac{s_2^2}{n_2}}}.$$

Sous $H_0$, $t$ suit approximativement une loi de Student dont le nombre de degrés de liberté est donné par la formule de **Welch-Satterthwaite** :

$$\nu = \frac{\left(\dfrac{s_1^2}{n_1}+\dfrac{s_2^2}{n_2}\right)^2}{\dfrac{(s_1^2/n_1)^2}{n_1-1}+\dfrac{(s_2^2/n_2)^2}{n_2-1}}.$$

L'intervalle de confiance au niveau $1-\alpha$ est $(\bar x_1-\bar x_2) \pm t_{1-\alpha/2;\,\nu}\sqrt{s_1^2/n_1+s_2^2/n_2}$.

## 3. Test de Student (variances égales)

On estime une variance commune, dite **groupée** :

$$s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}, \qquad t = \frac{(\bar x_1-\bar x_2)-\Delta_0}{s_p\sqrt{\dfrac1{n_1}+\dfrac1{n_2}}}, \qquad \nu = n_1+n_2-2.$$

Si les variances diffèrent **et** les effectifs diffèrent, ce test a un risque α réel différent du risque annoncé (le grand échantillon « impose » sa variance). C'est la raison pour laquelle Welch est recommandé par défaut : quand les variances sont égales, il perd très peu de puissance.

## 4. Test apparié

On calcule les différences $d_i = x_{1,i} - x_{2,i}$, puis on fait un test d'une moyenne sur les $d_i$ :

$$t = \frac{\bar d - \Delta_0}{s_d/\sqrt n}, \qquad \nu = n-1.$$

Comme $\operatorname{Var}(X_1 - X_2) = \sigma_1^2 + \sigma_2^2 - 2\operatorname{Cov}(X_1,X_2)$, la variance des différences est faible quand les deux mesures d'un même objet sont fortement corrélées. C'est tout l'intérêt de l'appariement : il retire la variation entre objets.

## 5. Pourquoi une loi de Student ?

Si les données sont normales, $\bar X$ suit une loi normale et $(n-1)S^2/\sigma^2$ suit une loi du $\chi^2$ à $n-1$ degrés de liberté, indépendante de $\bar X$ (théorème de Cochran). Le rapport d'une normale centrée réduite et de la racine d'un $\chi^2$ divisé par ses degrés de liberté suit, par définition, une loi de **Student** (W. S. Gosset, 1908). Quand les données ne sont pas normales, le **théorème central limite** rend la statistique approximativement normale pour des effectifs assez grands ; le test reste alors valide de façon approchée, d'autant mieux que les distributions sont symétriques.

## 6. Risques, puissance et taille d'effet

| | $H_0$ vraie | $H_0$ fausse |
|---|---|---|
| On rejette $H_0$ | Erreur de 1ʳᵉ espèce (risque α) | Bonne décision (puissance $1-\beta$) |
| On ne rejette pas $H_0$ | Bonne décision | Erreur de 2ᵉ espèce (risque β) |

La puissance dépend de l'écart à détecter $\delta$, de la dispersion $\sigma$ et des effectifs. Pour deux groupes de même taille $n$, un test bilatéral et des variances égales, l'effectif nécessaire est approximativement

$$n \approx 2\,\frac{(z_{1-\alpha/2} + z_{1-\beta})^2\,\sigma^2}{\delta^2}.$$

La **taille d'effet** de Cohen, $d = (\bar x_1-\bar x_2)/s_p$, exprime l'écart en nombre d'écarts-types : elle permet de juger l'importance pratique indépendamment de $n$.

## 7. Alternatives non paramétriques

- **Mann-Whitney (Wilcoxon rang-somme)** pour deux échantillons indépendants : il compare les rangs des observations. Il teste en fait si une observation d'un groupe tend à être plus grande qu'une observation de l'autre ; il ne compare des médianes que si les deux distributions ont la même forme.
- **Wilcoxon signé** pour des données appariées : il utilise les rangs des différences et suppose leur distribution symétrique.

Ces tests sont robustes aux valeurs extrêmes. Pour des données normales, leur efficacité relative asymptotique vaut $3/\pi \approx 0{,}955$ : ils perdent très peu.

## 8. Pièges méthodologiques

- **Comparaisons multiples** : avec $k$ tests indépendants au seuil α, la probabilité d'au moins une fausse alarme vaut $1-(1-\alpha)^k$ (40 % pour 10 tests à 5 %). Pour plus de deux groupes : ANOVA puis comparaisons de Tukey.
- **Significatif ≠ important** : avec de grands effectifs, un écart minuscule devient significatif. Raisonnez avec l'intervalle de confiance.
- **Démontrer une équivalence** : un test non significatif ne prouve pas l'égalité. Pour montrer que deux procédés sont équivalents à ±δ près, on utilise deux tests unilatéraux (procédure TOST de Schuirmann).

## Références

- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, Wiley (chapitre 10).
- B. L. Welch, « The generalization of Student's problem when several different population variances are involved », *Biometrika*, 34 (1947).
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, section 7.3 « Comparisons based on data from two processes ».
- J. Cohen, *Statistical Power Analysis for the Behavioral Sciences*, 1988.
