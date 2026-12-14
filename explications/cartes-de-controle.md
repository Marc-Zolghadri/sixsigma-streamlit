# Concepts de base

## À quoi sert cet outil ?

Une carte de contrôle surveille un procédé **dans le temps**. Elle répond à une question : **le procédé est-il stable, ou quelque chose a-t-il changé ?**

Elle sépare deux types de variation :

| Type de variation | Origine | Exemple | Que faire ? |
|---|---|---|---|
| **Cause commune** | Petites causes nombreuses, toujours présentes. | Légères vibrations, petites différences de matière. | Ne pas régler à chaque pièce. Pour réduire cette variation, il faut changer le procédé. |
| **Cause spéciale** | Événement précis, inhabituel. | Outil cassé, nouveau lot de matière, mauvais réglage. | Trouver la cause et la supprimer. |

Un procédé qui n'a que des causes communes est **sous contrôle** (stable). Son comportement futur est prévisible.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Ligne centrale (LC)** | Moyenne de la statistique suivie. |
| **Limite de contrôle supérieure (LCS) / inférieure (LCI)** | Limites calculées à partir du procédé, à ± 3 écarts-types de la ligne centrale. |
| **Sous-groupe** | Petit groupe de pièces prélevées ensemble, par exemple 5 pièces consécutives. |
| **Phase 1** | Période de référence qui sert à calculer les limites. |
| **Phase 2** | Surveillance : on compare les nouveaux points aux limites figées de la phase 1. |
| **Règle de détection** | Motif de points qui signale une cause spéciale probable. |

**Attention :** les limites de contrôle **ne sont pas** les limites de tolérance. Les limites de contrôle viennent du procédé. Les limites de tolérance viennent du client.

## Quelle carte choisir ?

| Ce que vous mesurez | Carte |
|---|---|
| Une mesure à la fois (une pièce par lot, un résultat par jour) | **I-MR** (valeurs individuelles et étendues mobiles) |
| Des sous-groupes de 2 à 9 pièces | **X̄-R** (moyennes et étendues) |
| Des sous-groupes de 10 pièces ou plus | **X̄-S** (moyennes et écarts-types) |
| La **proportion** de pièces défectueuses, effectif variable | **p** |
| Le **nombre** de pièces défectueuses, effectif constant | **np** |
| Le nombre de **défauts par unité**, taille d'unité variable | **u** |
| Le **nombre de défauts**, zone inspectée constante | **c** |

Une pièce **défectueuse** est bonne ou mauvaise (oui / non). Un **défaut** se compte : une pièce peut avoir 3 rayures.

## Un exemple simple

On pèse 40 sachets de 500 g, l'un après l'autre.

1. La carte I-MR calcule la moyenne : 500,2 g. C'est la ligne centrale.
2. Elle calcule les limites à partir des écarts entre sachets successifs : 496,0 g et 504,4 g.
3. Le sachet n° 27 pèse 495,6 g. Il est sous la LCI : c'est un signal.
4. On cherche la cause : la trémie était mal remplie. On corrige.
5. On peut alors exclure ce point du calcul des limites, car sa cause est connue et supprimée.

## Comment utiliser la page

1. Choisissez le **type de carte**.
2. Choisissez les données et leur disposition (une colonne avec un identifiant de sous-groupe, une taille de sous-groupe constante, ou un sous-groupe par ligne).
3. Ouvrez **Calcul des limites** si nécessaire :
   - **Limites calculées sur les N premiers points** : phase 1 sur N points, puis surveillance des points suivants avec ces limites figées ;
   - **Points exclus** : points dont la cause spéciale est identifiée et supprimée ;
   - pour les cartes p et u, **limites constantes avec n̄** si les effectifs varient peu.
4. Choisissez le jeu de **règles de détection** : celui du site (Nelson / Minitab) ou celui du cours MSPR (Western Electric).
5. Lisez la carte : les points signalés sont marqués et listés.

## Comment lire la carte

1. **Lisez d'abord la carte de dispersion** (MR, R ou S). Si elle n'est pas stable, les limites de la carte des moyennes ne sont pas fiables.
2. Lisez ensuite la carte des moyennes ou des valeurs.
3. Cherchez les signaux :
   - un point **au-delà d'une limite** ;
   - une **longue suite de points du même côté** de la ligne centrale (décalage de la moyenne) ;
   - une **suite de points qui montent ou qui descendent** (dérive, usure) ;
   - **2 points sur 3 près d'une limite** (début de décalage).
4. Pour chaque signal, cherchez **quand** il commence et **ce qui a changé** à ce moment.

## Que faire en cas de signal ?

- Arrêtez-vous, puis appliquez le **plan de réaction** du poste.
- Cherchez la cause avec les personnes du poste (outil, matière, réglage, opérateur, mesure).
- Notez l'événement sur la carte.
- Si la cause est supprimée, vous pouvez exclure le point du calcul des limites.
- **Ne réglez pas** la machine si aucun signal n'apparaît. Régler sur une variation de cause commune **augmente** la dispersion.

## Erreurs fréquentes

- Tracer les limites de tolérance à la place des limites de contrôle.
- Recalculer les limites à chaque nouveau point : une dérive lente devient alors invisible.
- Exclure un point gênant sans connaître sa cause.
- Mélanger dans un même sous-groupe des pièces de deux machines ou de deux équipes.
- Activer toutes les règles en même temps : les fausses alarmes deviennent nombreuses.

## Pour résumer

- Une carte de contrôle dit **quand** le procédé change, pas **pourquoi**.
- Les limites viennent du procédé, pas du client.
- Stable ne veut pas dire capable : un procédé stable peut produire des pièces hors tolérance (voir la page **Capabilité**).

# Pour aller plus loin

## 1. Le modèle de Shewhart

W. A. Shewhart (1931) modélise une statistique $W$ suivie dans le temps (moyenne, étendue, proportion…) de moyenne $\mu_W$ et d'écart-type $\sigma_W$ quand le procédé est stable. La carte trace

$$LC = \mu_W, \qquad LCS = \mu_W + L\,\sigma_W, \qquad LCI = \mu_W - L\,\sigma_W, \qquad L = 3.$$

Le choix $L = 3$ est **économique**, pas probabiliste au sens strict. Pour une statistique normale, la probabilité qu'un point sorte alors que le procédé est stable vaut $2\,\Phi(-3) = 0{,}0027$.

## 2. Longueur moyenne de série (ARL)

Si chaque point a une probabilité $p$ de déclencher un signal, le nombre de points avant le premier signal suit une loi géométrique, d'espérance $ARL = 1/p$.

- Procédé stable : $ARL_0 = 1/0{,}0027 \approx 370$ points entre deux fausses alarmes (règle 1 seule).
- Décalage de la moyenne de $\delta\sigma$ pour une carte $\bar X$ avec des sous-groupes de taille $n$ : $p = \Phi(-3+\delta\sqrt n) + \Phi(-3-\delta\sqrt n)$.

| Décalage δ (en σ) | 0,5 | 1 | 1,5 | 2 |
|---|---|---|---|---|
| $ARL_1$, carte I ($n=1$) | 155 | 44 | 15 | 6,3 |
| $ARL_1$, carte $\bar X$ ($n=5$) | 33 | 4,5 | 1,6 | 1,1 |

Les sous-groupes rendent la carte $\bar X$ bien plus sensible aux petits décalages. Les règles supplémentaires (suites, 2 sur 3) améliorent aussi la détection des petits décalages, au prix d'un $ARL_0$ plus court : environ 90 points avec les quatre règles de Western Electric.

## 3. Constantes des cartes aux mesures

Elles découlent de la loi de l'étendue $R$ et de l'écart-type $s$ d'un échantillon normal de taille $n$ : $E[R] = d_2\sigma$, $\sigma_R = d_3\sigma$, $E[s] = c_4\sigma$.

| Carte | Ligne centrale | Limites |
|---|---|---|
| I | $\bar x$ | $\bar x \pm 3\,\overline{MR}/d_2$, $d_2(2) = 1{,}128$ |
| MR | $\overline{MR}$ | $[0 ;\ D_4\overline{MR}]$, $D_4(2) = 3{,}267$ |
| $\bar X$ (avec R) | $\bar{\bar x}$ | $\bar{\bar x} \pm A_2\bar R$, avec $A_2 = 3/(d_2\sqrt n)$ |
| R | $\bar R$ | $[D_3\bar R ;\ D_4\bar R]$, avec $D_{3,4} = 1 \mp 3d_3/d_2$ (borné à 0) |
| $\bar X$ (avec S) | $\bar{\bar x}$ | $\bar{\bar x} \pm 3\,\bar s/(c_4\sqrt n)$ |
| S | $\bar s$ | $\bar s\left(1 \pm 3\sqrt{1-c_4^2}/c_4\right)$ |

Pour $n = 5$ : $d_2 = 2{,}326$, $A_2 = 0{,}577$, $D_3 = 0$, $D_4 = 2{,}114$.

La carte $\bar X$ utilise la variation **à l'intérieur** des sous-groupes pour fixer ses limites. Elle compare donc la variation **entre** sous-groupes à la variation **intra**. C'est le principe du **sous-groupe rationnel** : un sous-groupe doit contenir uniquement la variation de cause commune, pour que toute cause spéciale apparaisse entre les sous-groupes.

## 4. Cartes aux attributs

- **p et np** : le nombre de défectueux dans un échantillon de taille $n$ suit une loi binomiale $\mathcal B(n,p)$, d'où $\sigma_{\hat p} = \sqrt{p(1-p)/n}$ et les limites $\bar p \pm 3\sqrt{\bar p(1-\bar p)/n_i}$.
- **c et u** : le nombre de défauts suit une loi de Poisson, de variance égale à la moyenne, d'où $\bar c \pm 3\sqrt{\bar c}$ et $\bar u \pm 3\sqrt{\bar u/n_i}$.
- Une LCI négative est remplacée par 0.
- Quand $n_i$ varie, les limites varient. L'option « limites constantes avec $\bar n$ » est acceptable si tous les $n_i$ restent à ±25 % de $\bar n$.
- Avec de très grands effectifs, la variation réelle dépasse souvent le modèle binomial ou de Poisson (**surdispersion**) : presque tous les points sortent. La carte **p' de Laney** corrige ce problème en estimant la variation entre échantillons.

## 5. Sous-groupes de tailles différentes

Pour une carte $\bar X$-R avec des tailles $n_i$ variables, la page estime $\hat\sigma = \frac1k\sum R_i/d_2(n_i)$, puis trace pour chaque sous-groupe $\bar{\bar x} \pm 3\hat\sigma/\sqrt{n_i}$, $LC(R)_i = d_2(n_i)\hat\sigma$ et $LCS(R)_i = D_4(n_i)\,d_2(n_i)\,\hat\sigma$. Avec des tailles égales, on retrouve $A_2\bar R$ et $D_4\bar R$.

## 6. Phase 1 et phase 2

- **Phase 1 (analyse rétrospective)** : on calcule des limites d'essai, on enquête sur les signaux, on exclut les points dont la cause est identifiée et supprimée, puis on recalcule. On répète jusqu'à obtenir une période stable de référence. Une règle pratique demande au moins 20 à 25 sous-groupes.
- **Phase 2 (surveillance)** : les limites sont **figées**. Un recalcul incluant les nouveaux points déplacerait la ligne centrale et élargirait les limites, ce qui masquerait la dérive même que l'on cherche.

L'estimation des limites en phase 1 introduit elle-même une incertitude : avec peu de sous-groupes, l'$ARL_0$ réel peut être nettement plus court que 370.

## 7. Jeux de règles

| Règle | Nelson / Minitab (site) | Cours MSPR (Western Electric) |
|---|---|---|
| 1 point au-delà de 3σ | oui | oui |
| Suite du même côté | 9 points | 8 points |
| Suite croissante ou décroissante | 6 points | 8 points |
| 2 points sur 3 au-delà de 2σ | oui | (règle 4, activable) |
| 4 points sur 5 au-delà de 1σ | (règle 5, activable) | (activable) |

Chaque règle ajoute une probabilité de fausse alarme. Il faut choisir les règles **avant** d'analyser la carte.

## 8. Limites du modèle

- **Autocorrélation** : si les mesures successives sont corrélées (procédés chimiques, températures), les limites de Shewhart sont trop étroites. On modélise alors la série (ARIMA) et on surveille les résidus.
- **Non-normalité** : la carte I y est sensible. Les cartes $\bar X$ le sont peu, grâce au théorème central limite.
- **Petits décalages persistants** : les cartes **CUSUM** (somme cumulée) et **EWMA** (moyenne mobile à pondération exponentielle) les détectent plus vite que Shewhart.

## Références

- W. A. Shewhart, *Economic Control of Quality of Manufactured Product*, 1931.
- D. C. Montgomery, *Introduction to Statistical Quality Control*, Wiley (chapitres 5 à 7).
- Western Electric, *Statistical Quality Control Handbook*, 1956.
- L. S. Nelson, « The Shewhart control chart — tests for special causes », *Journal of Quality Technology*, 16 (1984).
- D. B. Laney, « Improved control charts for attributes », *Quality Engineering*, 14 (2002).
- AIAG, *Statistical Process Control (SPC) Reference Manual*.
