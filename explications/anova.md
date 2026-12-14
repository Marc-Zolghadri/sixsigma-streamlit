# Concepts de base

## À quoi sert cet outil ?

L'ANOVA (**AN**alyse **O**f **VA**riance, analyse de la variance) compare les moyennes de **trois groupes ou plus** en un seul test. Exemples :

- Les trois fournisseurs livrent-ils un acier de même dureté moyenne ?
- Les trois équipes produisent-elles le même diamètre moyen ?
- Les quatre réglages donnent-ils le même temps de cycle ?

## Pourquoi ne pas faire plusieurs tests t ?

Avec 3 groupes, il y a 3 paires à comparer ; avec 5 groupes, 10 paires. Chaque test a 5 % de risque de fausse alarme. Avec 10 tests, le risque d'**au moins une** fausse alarme monte à environ 40 %. L'ANOVA fait **un seul** test global, au risque de 5 %.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Facteur** | La variable qui définit les groupes (fournisseur, équipe, machine). |
| **Niveau** | Chaque valeur du facteur (fournisseur A, B, C). |
| **Variation entre groupes** | Écarts entre les moyennes des groupes. |
| **Variation intra-groupes** | Écarts des valeurs autour de la moyenne de leur groupe (le « bruit »). |
| **Statistique F** | Rapport entre variation entre groupes et variation intra-groupes. |
| **Comparaison de Tukey** | Après l'ANOVA, elle indique **quelles paires** de groupes diffèrent. |

## L'idée de l'ANOVA

Imaginez trois groupes de mesures.

- Si les moyennes des groupes sont **très éloignées** par rapport à la dispersion à l'intérieur des groupes, les groupes diffèrent vraiment : F est grand.
- Si les moyennes sont **proches** par rapport à cette dispersion, les écarts peuvent venir du hasard : F est proche de 1.

## Un exemple simple

Dureté (HRC) de 15 éprouvettes par fournisseur :

| Fournisseur | Moyenne |
|---|---|
| A | 24,1 |
| B | 24,3 |
| C | 25,7 |

1. ANOVA : F = 19,2, p < 0,001. Au moins un fournisseur diffère.
2. Tukey : C diffère de A et de B ; A et B ne diffèrent pas.
3. Conclusion : le fournisseur C livre un acier plus dur, d'environ 1,5 HRC.

## Comment utiliser la page

1. Choisissez les données : une colonne de valeurs et une colonne de groupe (« empilées »), ou une colonne par groupe.
2. Choisissez α.
3. Si les dispersions des groupes sont très différentes, cochez **ANOVA de Welch**.
4. Lisez la décision, le tableau d'ANOVA et les boîtes à moustaches.
5. Lisez ensuite les **comparaisons de Tukey** et les vérifications des conditions (Levene, Bartlett, Kruskal-Wallis).

## Les conditions à respecter

| Condition | Vérification | Si elle n'est pas remplie |
|---|---|---|
| Observations indépendantes | Plan de collecte | Revoir la collecte. |
| Normalité dans chaque groupe | Test de normalité, boîtes à moustaches | Avec assez de données, l'ANOVA reste robuste ; sinon, Kruskal-Wallis. |
| Même dispersion dans chaque groupe | Levene (ou Bartlett si les données sont normales) | ANOVA de Welch. |

## Erreurs fréquentes

- S'arrêter à « p < 0,05 » sans faire les comparaisons de Tukey : on ne sait pas **quels** groupes diffèrent.
- Faire des tests t deux à deux sans correction.
- Oublier de regarder si les écarts sont importants pour le métier.

## Pour résumer

- L'ANOVA compare plusieurs moyennes en un seul test.
- F compare la variation entre groupes et la variation intra-groupes.
- Tukey dit quelles paires diffèrent.

# Pour aller plus loin

## 1. Modèle

$$y_{ij} = \mu + \tau_i + \varepsilon_{ij}, \qquad i = 1..k,\ j = 1..n_i, \qquad \varepsilon_{ij} \sim \mathcal N(0,\sigma^2) \text{ i.i.d.}, \qquad \sum n_i\tau_i = 0.$$

$H_0 : \tau_1 = \dots = \tau_k = 0$.

## 2. Décomposition de la variance

$$\underbrace{\sum_{i,j}(y_{ij}-\bar y)^2}_{SC_T} = \underbrace{\sum_i n_i(\bar y_i-\bar y)^2}_{SC_{entre}} + \underbrace{\sum_{i,j}(y_{ij}-\bar y_i)^2}_{SC_{intra}}.$$

| Source | ddl | Carré moyen | $E[CM]$ |
|---|---|---|---|
| Entre | $k-1$ | $CM_E = SC_{entre}/(k-1)$ | $\sigma^2 + \frac{\sum n_i\tau_i^2}{k-1}$ |
| Intra | $N-k$ | $CM_R = SC_{intra}/(N-k)$ | $\sigma^2$ |

Sous $H_0$, $F = CM_E/CM_R \sim F_{k-1,\,N-k}$. Avec $k = 2$, $F = t^2$ (test de Student à variances égales).

Le rapport $\eta^2 = SC_{entre}/SC_T$ mesure la part de variation expliquée par le facteur.

## 3. ANOVA de Welch

Quand les variances diffèrent, Welch (1951) pondère chaque groupe par $w_i = n_i/s_i^2$ :

$$F_W = \frac{\frac{1}{k-1}\sum w_i(\bar y_i - \tilde y)^2}{1 + \frac{2(k-2)}{k^2-1}\sum\frac{(1-w_i/W)^2}{n_i-1}}, \qquad \tilde y = \frac{\sum w_i\bar y_i}{W},\ W = \sum w_i,$$

comparé à une loi $F$ à $k-1$ et $\nu$ degrés de liberté, avec $\nu = \frac{k^2-1}{3\sum\frac{(1-w_i/W)^2}{n_i-1}}$.

## 4. Comparaisons multiples de Tukey (HSD)

Pour chaque paire, $q = \frac{|\bar y_i - \bar y_j|}{\sqrt{\frac{CM_R}{2}\left(\frac{1}{n_i}+\frac{1}{n_j}\right)}}$ est comparé à la loi de l'**étendue studentisée** $q_{k,\,N-k}$. Le risque de fausse alarme est contrôlé pour **l'ensemble** des comparaisons (*family-wise error rate*). Variante de Tukey-Kramer pour des effectifs inégaux. Alternatives : Dunnett (comparaison à un témoin), Games-Howell (variances inégales), Bonferroni.

## 5. Kruskal-Wallis

Test non paramétrique fondé sur les rangs $R_{ij}$ de toutes les observations :

$$H = \frac{12}{N(N+1)}\sum_i \frac{R_{i\cdot}^2}{n_i} - 3(N+1) \approx \chi^2_{k-1}.$$

Il teste l'égalité des distributions (et donc des médianes, si les formes sont identiques).

## 6. Robustesse

- Non-normalité : effet faible si les effectifs sont équilibrés et pas trop petits.
- Hétérogénéité des variances : effet important si les effectifs sont **déséquilibrés** ; le risque réel augmente quand les petits groupes ont les plus grandes variances.
- Dépendance entre observations : effet le plus grave ; aucune correction a posteriori n'est simple.

## Références

- D. C. Montgomery, *Design and Analysis of Experiments*, Wiley (chapitre 3).
- J. W. Tukey, « Comparing individual means in the analysis of variance », *Biometrics*, 5 (1949).
- B. L. Welch, « On the comparison of several mean values: an alternative approach », *Biometrika*, 38 (1951).
- W. H. Kruskal, W. A. Wallis, « Use of ranks in one-criterion variance analysis », *JASA*, 47 (1952).
