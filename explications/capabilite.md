# Concepts de base

## À quoi sert cet outil ?

Cet outil compare deux choses :

- **ce que le client accepte** : la tolérance, entre la limite inférieure (LSI) et la limite supérieure (LSS) ;
- **ce que le procédé produit** : la position et la dispersion des pièces.

Le résultat est un nombre simple, l'**indice de capabilité**. Plus l'indice est grand, moins le procédé fait de pièces hors tolérance.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Procédé** | Ensemble machine, outil, méthode, matière et personnes qui fabrique une caractéristique. |
| **Tolérance** | Écart permis entre LSI et LSS. Exemple : 25,000 ± 0,010 mm donne une tolérance de 0,020 mm. |
| **LSI / LSS** | Limite de spécification inférieure / supérieure. Le client les fixe. |
| **Moyenne μ** | Position du procédé : la valeur autour de laquelle les pièces se regroupent. |
| **Écart-type σ** | Dispersion du procédé : l'écart « typique » entre une pièce et la moyenne. |
| **Centrage** | Distance entre la moyenne et le milieu de la tolérance. |
| **PPM** | Parties par million : nombre de pièces hors tolérance sur un million de pièces. |

## L'idée en une image

Imaginez une voiture qui entre dans un garage.

- La **largeur du garage** est la tolérance.
- La **largeur de la voiture** est la dispersion du procédé (environ 6 σ).
- **Cp** dit si la voiture est plus étroite que le garage.
- **Cpk** dit si la voiture entre **sans toucher un mur**, compte tenu de sa position réelle.

Une voiture étroite (Cp élevé) mal garée, contre un mur, touche quand même ce mur (Cpk faible).

## Les quatre indices

| Indice | Question posée | Écart-type utilisé |
|---|---|---|
| **Cp** | La dispersion tient-elle dans la tolérance ? (potentiel) | σ intra (court terme) |
| **Cpk** | Le procédé, tel qu'il est centré, reste-t-il dans la tolérance ? | σ intra (court terme) |
| **Pp** | Même question que Cp, sur toute la période observée | σ global (long terme) |
| **Ppk** | Même question que Cpk, sur toute la période observée | σ global (long terme) |

- **σ intra** mesure la dispersion entre des pièces fabriquées **l'une après l'autre**. Il montre ce que le procédé sait faire au mieux.
- **σ global** mesure la dispersion de **toutes** les pièces. Il contient aussi les dérives, les réglages et les changements de lot.

## Un exemple simple

Un diamètre a une tolérance de 25,000 ± 0,010 mm. Donc LSI = 24,990 et LSS = 25,010.
Le procédé a un écart-type σ = 0,002 mm.

1. Cp = tolérance / (6 σ) = 0,020 / 0,012 = **1,67**. La dispersion occupe 60 % de la tolérance. C'est bien.
2. La moyenne est μ = 25,004 mm. Le procédé est décalé de 0,004 mm vers le haut.
3. Distance à la LSS : 25,010 − 25,004 = 0,006 mm. Cpk = 0,006 / (3 × 0,002) = **1,00**.
4. Conclusion : le procédé est bon, mais **mal centré**. Si vous recentrez à 25,000, Cpk monte à 1,67.

## Comment utiliser la page

1. Choisissez **Données** (vous avez les mesures) ou **Paramètres** (vous connaissez μ et σ).
2. Avec des données, choisissez la colonne de mesure.
3. Indiquez comment calculer σ intra :
   - **Mesures individuelles** : une mesure à la fois, dans l'ordre de fabrication ;
   - **Taille de sous-groupe constante** : par exemple 5 pièces consécutives à chaque prélèvement ;
   - **Colonne d'identifiant de sous-groupe** : une colonne dit à quel prélèvement appartient chaque mesure.
4. Saisissez la LSI, la LSS, et la cible si elle existe.
5. Lisez les quatre indices, le message de conclusion, le graphique et le tableau.

## Comment lire les résultats

| Valeur de Cpk ou Ppk | Lecture habituelle |
|---|---|
| inférieure à 1 | Non capable : le procédé fait des pièces hors tolérance. |
| de 1 à 1,33 | Juste capable : peu de marge. |
| 1,33 ou plus | Capable : c'est l'exigence la plus fréquente. |
| 1,67 ou plus | Très bon (exigence fréquente pour une caractéristique de sécurité). |
| 2 ou plus | Niveau « Six Sigma » à court terme. |

Comparez aussi les indices entre eux :

- **Cp élevé et Cpk faible** : le procédé est **décentré**. Il faut régler la moyenne.
- **Cp faible** : le procédé est **trop dispersé**. Un réglage ne suffit pas.
- **Cpk nettement plus grand que Ppk** : le procédé **dérive** ou change entre les prélèvements (usure, réglages, lots). Regardez une carte de contrôle.

Le graphique montre l'histogramme des données, deux courbes en cloche (σ intra en bleu, σ global en pointillé orange) et les limites en rouge. Les parties des courbes au-delà des limites rouges représentent les pièces hors tolérance attendues.

## Les conditions à respecter

- Le procédé doit être **stable** : vérifiez d'abord avec une carte de contrôle. Sur un procédé instable, l'indice ne prédit rien.
- Les données doivent suivre à peu près une **loi normale** (courbe en cloche). La page affiche un test de Shapiro-Wilk. Si la loi n'est pas normale, utilisez la page **Identifier la distribution**.
- Le moyen de mesure doit être **fiable** : vérifiez-le avec la page **Gage R&R**.
- Il faut **assez de données** : au moins 50 valeurs, de préférence 100 ou plus.

## Erreurs fréquentes

- Calculer une capabilité sur un procédé instable.
- Confondre les **limites de spécification** (le client) et les **limites de contrôle** (le procédé).
- Ne regarder que Cp : Cp ignore le centrage.
- Croire que « zéro pièce hors tolérance observée » prouve que le procédé est capable. Sur 50 pièces, un procédé à 1 % de défauts n'en montre souvent aucun.

## Pour résumer

- Cp et Pp mesurent la **dispersion**. Cpk et Ppk mesurent la **dispersion et le centrage**.
- Les indices « C » parlent du court terme. Les indices « P » parlent du long terme.
- Le but habituel est Cpk et Ppk ≥ 1,33 sur un procédé stable.

# Pour aller plus loin

## 1. Définitions formelles

Soit $X$ la caractéristique, de moyenne $\mu$ et d'écart-type $\sigma$, et un intervalle de spécification $[LSI ; LSS]$.

$$C_p = \frac{LSS-LSI}{6\sigma} \qquad C_{pl} = \frac{\mu-LSI}{3\sigma} \qquad C_{pu} = \frac{LSS-\mu}{3\sigma} \qquad C_{pk} = \min(C_{pl},\, C_{pu})$$

Avec le milieu de la tolérance $m = (LSI+LSS)/2$ et la demi-tolérance $d = (LSS-LSI)/2$, on obtient l'écriture équivalente :

$$C_{pk} = \frac{d - |\mu - m|}{3\sigma} = C_p\,(1-k), \qquad k = \frac{|\mu-m|}{d}.$$

$k$ est le **taux de décentrage**. On a toujours $C_{pk} \le C_p$, avec égalité si le procédé est centré.
Avec une seule limite (par exemple LSS seule), seul l'indice unilatéral $C_{pu}$ a un sens : $C_p$ n'existe pas.

Les indices de **performance** $P_p$, $P_{pk}$ utilisent l'écart-type global $s$ de toutes les données :

$$s = \sqrt{\frac{1}{N-1}\sum_{i=1}^{N}(x_i-\bar x)^2}.$$

## 2. Estimation de σ intra

L'écart-type intra mesure la variation de **cause commune** à l'intérieur de sous-groupes rationnels (pièces produites dans des conditions aussi semblables que possible). La page utilise les estimateurs de Shewhart :

| Données | Estimateur | Constante |
|---|---|---|
| Valeurs individuelles | $\hat\sigma = \overline{MR}/d_2$, avec $MR_i = \lvert x_i - x_{i-1}\rvert$ | $d_2(2) = 1{,}128$ |
| Sous-groupes de taille $n \le 9$ | $\hat\sigma = \bar R / d_2(n)$ | $d_2(5) = 2{,}326$ |
| Sous-groupes plus grands ou de tailles différentes | $\hat\sigma = s_p / c_4$, $s_p$ écart-type groupé | $c_4 \to 1$ quand $n$ grandit |

Les constantes viennent de la loi normale : si $X \sim \mathcal N(\mu,\sigma^2)$, l'étendue $R$ d'un échantillon de taille $n$ vérifie $E[R] = d_2(n)\,\sigma$, et l'écart-type $s$ vérifie $E[s] = c_4(n)\,\sigma$. Diviser par $d_2$ ou $c_4$ rend l'estimateur sans biais.

## 3. Lien entre σ intra et σ global

Si le procédé subit des variations entre sous-groupes (dérive, réglages, lots), la variance totale se décompose :

$$\sigma^2_{global} = \sigma^2_{intra} + \sigma^2_{entre}.$$

Donc $P_p \le C_p$ et $P_{pk} \le C_{pk}$ (aux fluctuations d'échantillonnage près). Un rapport $P_{pk}/C_{pk}$ nettement inférieur à 1 mesure la part de variation qu'une maîtrise du procédé (carte de contrôle, réglage, maintenance) permettrait de récupérer.

## 4. Des indices aux PPM

Sous l'hypothèse normale :

$$p_{LSI} = \Phi\!\left(\frac{LSI-\mu}{\sigma}\right) = \Phi(-3C_{pl}), \qquad p_{LSS} = 1-\Phi\!\left(\frac{LSS-\mu}{\sigma}\right) = \Phi(-3C_{pu}),$$

$$PPM = 10^6\,(p_{LSI} + p_{LSS}), \qquad \Phi(-3C_{pk}) \le p_{total} \le 2\,\Phi(-3C_{pk}).$$

Quelques repères (procédé centré, $C_p = C_{pk}$) :

| $C_{pk}$ | 0,67 | 1,00 | 1,33 | 1,67 | 2,00 |
|---|---|---|---|---|---|
| PPM (deux côtés) | 45 500 | 2 700 | 63 | 0,6 | 0,002 |

Le **Z bench** est la valeur $Z$ telle que $1-\Phi(Z) = p_{total}$ : il ramène deux queues à une seule queue équivalente. Le **niveau sigma** de la page vaut $Z_{bench,LT} + 1{,}5$. Ce décalage de 1,5 σ est une **convention** de Motorola : il suppose que la moyenne bouge d'environ 1,5 σ à long terme. Ainsi un procédé « 6 sigma » ($C_p = 2$ à court terme) donne 3,4 PPM à long terme. Il ne s'agit pas d'une loi physique : quand on dispose de données long terme, on préfère $P_{pk}$ et les PPM observés.

## 5. Incertitude sur les indices

Un indice est **estimé** à partir d'un échantillon : il a donc une incertitude.

- Pour $C_p$, avec $\nu$ degrés de liberté ($\nu = N-1$ pour $s$) :
$$\hat C_p\sqrt{\frac{\chi^2_{\alpha/2;\,\nu}}{\nu}} \;\le\; C_p \;\le\; \hat C_p\sqrt{\frac{\chi^2_{1-\alpha/2;\,\nu}}{\nu}}.$$
- Pour $C_{pk}$, l'approximation de Bissell (1990) donne :
$$\hat C_{pk} \pm z_{1-\alpha/2}\sqrt{\frac{1}{9N} + \frac{\hat C_{pk}^2}{2(N-1)}}.$$

Exemple : avec $N = 50$ et $\hat C_{pk} = 1{,}33$, l'intervalle à 95 % va d'environ 1,05 à 1,61. Avec $N = 30$, on ne peut presque rien conclure à 1,33 près. C'est pourquoi on demande souvent au moins 100 à 125 valeurs.

## 6. Indice de Taguchi $C_{pm}$

Quand une cible $T$ existe, $C_{pm}$ pénalise l'écart à la cible, et pas seulement aux limites :

$$C_{pm} = \frac{LSS-LSI}{6\sqrt{\sigma^2 + (\mu-T)^2}}.$$

Il découle de la **fonction de perte quadratique** de Taguchi : la perte moyenne vaut $k\,[\sigma^2 + (\mu-T)^2]$. Toute pièce éloignée de la cible coûte, même si elle est dans la tolérance.

## 7. Données non normales

Les formules ci-dessus supposent la loi normale. Pour une caractéristique asymétrique (rugosité, temps, planéité, faux-rond), la **méthode des percentiles** (ISO 22514-2, Clements 1989) remplace $\mu \pm 3\sigma$ par les quantiles $P_{0,135\,\%}$, $P_{50\,\%}$ et $P_{99,865\,\%}$ de la loi ajustée :

$$P_p = \frac{LSS-LSI}{P_{99,865}-P_{0,135}}, \qquad P_{pu} = \frac{LSS - P_{50}}{P_{99,865}-P_{50}}, \qquad P_{pl} = \frac{P_{50}-LSI}{P_{50}-P_{0,135}}.$$

La page **Identifier la distribution** fait ce calcul. Une autre voie est la transformation des données (Box-Cox, Johnson).

## 8. Conditions de validité, en résumé

1. **Stabilité statistique** (Shewhart) : sans elle, la distribution future est inconnue et l'indice n'a pas de valeur prédictive.
2. **Système de mesure capable** : la variance observée vaut $\sigma^2_{procédé} + \sigma^2_{mesure}$ ; un Gage R&R médiocre dégrade artificiellement l'indice.
3. **Modèle de loi adapté** : normalité vérifiée, ou méthode non normale.
4. **Échantillon représentatif** : toutes les sources de variation du long terme (équipes, lots, outils) doivent être présentes pour $P_p$, $P_{pk}$.

## Références

- D. C. Montgomery, *Introduction to Statistical Quality Control*, Wiley (chapitre « Process and Measurement System Capability Analysis »).
- S. Kotz, N. L. Johnson, *Process Capability Indices*, Chapman & Hall, 1993.
- ISO 22514-2 : *Méthodes statistiques dans la gestion de processus — Aptitude et performance*.
- AIAG, *Statistical Process Control (SPC) Reference Manual*, 2ᵉ éd.
- A. F. Bissell, « How reliable is your capability index? », *Applied Statistics*, 39 (1990).
