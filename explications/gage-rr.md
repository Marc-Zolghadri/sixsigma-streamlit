# Concepts de base

## À quoi sert cet outil ?

Avant de juger un procédé, il faut vérifier que l'on peut **croire les mesures**. Une étude **Gage R&R** (*Gauge Repeatability and Reproducibility*) répond à la question : **quelle part de la variation observée vient du moyen de mesure, et non des pièces ?**

Si le moyen de mesure varie trop, on risque :

- de rejeter des pièces bonnes ;
- d'accepter des pièces mauvaises ;
- de chercher des causes qui n'existent pas.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Répétabilité** | Variation quand **le même opérateur** mesure **la même pièce** plusieurs fois avec le même instrument. C'est la variation de l'instrument. |
| **Reproductibilité** | Variation entre **opérateurs différents** qui mesurent les mêmes pièces. C'est la variation de la méthode et des personnes. |
| **R&R** | Répétabilité et reproductibilité ensemble : toute la variation due à la mesure. |
| **Variation pièce à pièce** | Différences réelles entre les pièces. C'est ce que l'on veut voir. |
| **Interaction pièce × opérateur** | Un opérateur mesure certaines pièces différemment des autres (par exemple selon leur forme). |
| **ndc** | Nombre de catégories distinctes : combien de classes de pièces le système de mesure sait séparer. |

## L'étude type

- **10 pièces** choisies pour couvrir toute la plage de variation du procédé.
- **3 opérateurs**.
- Chaque opérateur mesure chaque pièce **2 ou 3 fois**, dans un **ordre aléatoire**, sans connaître ses résultats précédents.

On obtient 10 × 3 × 3 = 90 mesures.

## Un exemple simple

On mesure le diamètre de 10 arbres, avec 3 opérateurs et 3 essais.

- L'opératrice Inès mesure en moyenne 0,0017 mm de plus que les autres. C'est un problème de **reproductibilité** : chacun pose la pièce différemment sur le vé.
- Le résultat : % R&R / tolérance = 55 % et ndc = 4. Le système **n'est pas acceptable**.
- Après la mise en place d'un montage de mesure et d'un mode opératoire écrit : % R&R / tolérance = 13 % et ndc = 19. Le système devient acceptable.

## Comment utiliser la page

1. Choisissez les données : une ligne par mesure, avec une colonne pièce, une colonne opérateur et une colonne mesure.
2. Indiquez la **tolérance** (LSS − LSI) si vous la connaissez : la page calcule alors le % R&R par rapport à la tolérance.
3. Choisissez la méthode :
   - **ANOVA (Minitab)** : la méthode la plus complète ; elle mesure aussi l'interaction ;
   - **Moyennes et étendues (AIAG)** : la méthode du manuel MSA et du cours MSPR ; elle ne sépare pas l'interaction.
4. Choisissez l'étendue de l'étude : 6 σ (usage actuel) ou 5,15 σ (ancienne convention).
5. Lisez les indicateurs, le verdict, puis les graphiques.

## Comment lire les résultats

| Indicateur | Acceptable | Acceptable sous conditions | Non acceptable |
|---|---|---|---|
| **% R&R (variation d'étude)** | moins de 10 % | 10 % à 30 % | plus de 30 % |
| **% R&R / tolérance** | moins de 10 % | 10 % à 30 % | plus de 30 % |
| **ndc** | 5 ou plus | | moins de 5 |

- Utilisez le **% R&R / tolérance** si le moyen de mesure sert à **trier** les pièces (conforme / non conforme).
- Utilisez le **% R&R (variation d'étude)** si le moyen sert à **piloter** le procédé ou à faire de l'amélioration.
- **σ R&R / σ pièces** (critère du cours MSPR) : au-delà de 1, l'instrument varie plus que les pièces.

Les graphiques aident à trouver la cause :

- **Composantes** : quelle part vient de la répétabilité, de la reproductibilité et des pièces.
- **Mesures par pièce** : les mesures d'une même pièce doivent être groupées, et les pièces bien séparées.
- **Interaction** : les courbes des opérateurs doivent être parallèles. Des courbes qui se croisent signalent une interaction.

## Que faire si le système n'est pas acceptable ?

- **Répétabilité dominante** : l'instrument ou le montage est en cause (usure, jeu, résolution insuffisante, propreté, positionnement de la pièce).
- **Reproductibilité dominante** : la méthode est en cause (formation, mode opératoire, effort de mesure, lecture).

## Erreurs fréquentes

- Choisir 10 pièces presque identiques : la variation pièce à pièce est sous-estimée et le % R&R paraît mauvais.
- Laisser les opérateurs savoir quelle pièce ils mesurent : ils « corrigent » leurs résultats.
- Faire l'étude avec un instrument dont la résolution est trop grossière (voir la page **Résolution, biais, linéarité**).
- Oublier que le Gage R&R ne vérifie pas la **justesse** (le biais) : un instrument peut être très répétable et faux.

## Pour résumer

- Le Gage R&R mesure la variation due à la mesure.
- Moins de 10 % : bon. Plus de 30 % : il faut améliorer la mesure avant tout le reste.
- ndc doit être au moins égal à 5.

# Pour aller plus loin

## 1. Modèle d'ANOVA croisée à effets aléatoires

Pour la pièce $i$ ($i=1..p$), l'opérateur $j$ ($j=1..o$) et la répétition $k$ ($k=1..r$) :

$$y_{ijk} = \mu + P_i + O_j + (PO)_{ij} + \varepsilon_{ijk},$$

avec $P_i \sim \mathcal N(0,\sigma_P^2)$, $O_j \sim \mathcal N(0,\sigma_O^2)$, $(PO)_{ij} \sim \mathcal N(0,\sigma_{PO}^2)$, $\varepsilon_{ijk} \sim \mathcal N(0,\sigma^2)$, tous indépendants.

Espérances des carrés moyens :

| Source | ddl | $E[\text{CM}]$ |
|---|---|---|
| Pièces | $p-1$ | $\sigma^2 + r\sigma_{PO}^2 + or\,\sigma_P^2$ |
| Opérateurs | $o-1$ | $\sigma^2 + r\sigma_{PO}^2 + pr\,\sigma_O^2$ |
| Interaction | $(p-1)(o-1)$ | $\sigma^2 + r\sigma_{PO}^2$ |
| Répétabilité | $po(r-1)$ | $\sigma^2$ |

D'où les estimateurs (méthode des moments, valeurs négatives ramenées à 0) :

$$\hat\sigma^2_{répét} = CM_E, \quad \hat\sigma^2_{PO} = \frac{CM_{PO}-CM_E}{r}, \quad \hat\sigma^2_O = \frac{CM_O - CM_{PO}}{pr}, \quad \hat\sigma^2_P = \frac{CM_P-CM_{PO}}{or}.$$

Si le test de l'interaction ($F = CM_{PO}/CM_E$) donne $p > 0{,}25$, l'interaction est regroupée avec l'erreur (convention de Minitab) et le modèle est réestimé sans elle.

$$\sigma^2_{R\&R} = \sigma^2_{répét} + \sigma^2_O + \sigma^2_{PO}, \qquad \sigma^2_{total} = \sigma^2_{R\&R} + \sigma^2_P.$$

## 2. Indicateurs

$$\%R\&R_{étude} = 100\,\frac{\sigma_{R\&R}}{\sigma_{total}}, \qquad \%\text{contribution} = 100\,\frac{\sigma^2_{R\&R}}{\sigma^2_{total}}, \qquad \%R\&R_{tol} = 100\,\frac{k\,\sigma_{R\&R}}{LSS-LSI},$$

avec $k = 6$ (ou 5,15, qui couvre 99 % d'une loi normale). Attention : les % d'étude sont des rapports d'**écarts-types**, ils ne s'additionnent pas ; les % de contribution sont des rapports de **variances**, ils s'additionnent.

**Nombre de catégories distinctes** (Wheeler et Lyday) :

$$\text{ndc} = \left\lfloor \sqrt 2\,\frac{\sigma_P}{\sigma_{R\&R}} \right\rfloor = \lfloor 1{,}41\,\sigma_P/\sigma_{R\&R} \rfloor.$$

Il dérive du rapport de discrimination $\sqrt{2\rho/(1-\rho)}$, où $\rho = \sigma_P^2/\sigma_{total}^2$ est le coefficient de corrélation intraclasse.

## 3. Méthode des moyennes et étendues (AIAG)

- Répétabilité (EV) : $\hat\sigma_{répét} = \bar{\bar R}/d_2(r)$.
- Reproductibilité (AV) : $\hat\sigma_O^2 = \left(\frac{\bar X_{diff}}{d_2^*(o)}\right)^2 - \frac{\hat\sigma^2_{répét}}{pr}$ (ramené à 0 s'il est négatif), où $\bar X_{diff}$ est l'étendue des moyennes des opérateurs.
- Variation des pièces (PV) : $\hat\sigma_P = R_p/d_2^*(p)$, où $R_p$ est l'étendue des moyennes des pièces.

$d_2^*$ est la constante $d_2$ corrigée pour une seule étendue (Duncan). Cette méthode n'estime pas l'interaction et utilise moins bien l'information que l'ANOVA.

## 4. Lien entre mesure et capabilité

La variance observée d'un procédé vaut $\sigma^2_{obs} = \sigma^2_{procédé} + \sigma^2_{R\&R}$. Le $C_p$ observé est donc plus faible que le $C_p$ réel :

$$C_{p,obs} = \left(C_{p,réel}^{-2} + C_{p,mesure}^{-2}\right)^{-1/2}, \qquad C_{p,mesure} = \frac{LSS-LSI}{6\sigma_{R\&R}}.$$

Avec un % R&R / tolérance de 30 % ($C_{p,mesure} = 3{,}33$), un procédé réel à $C_p = 2$ apparaît à 1,71.

## 5. Risques de mauvaise classification

Près d'une limite de spécification, une pièce conforme peut être mesurée non conforme, et inversement. La probabilité dépend de $\sigma_{R\&R}$ et de la distance à la limite. On réduit ce risque avec une **zone de garde** : on accepte seulement les pièces mesurées à l'intérieur de $[LSI + g ;\ LSS - g]$, avec par exemple $g = 2\sigma_{R\&R}$ (voir ISO 14253-1 pour la règle de décision).

## 6. Mesures attributs et mesures destructives

- Pour des contrôles oui / non : étude **R&R attributs** (concordance, kappa de Cohen ou de Fleiss).
- Pour des mesures destructives : plan **emboîté** (*nested*), chaque opérateur mesurant des pièces différentes issues de lots homogènes.

## Références

- AIAG, *Measurement Systems Analysis (MSA) Reference Manual*, 4ᵉ éd., 2010.
- R. K. Burdick, C. M. Borror, D. C. Montgomery, *Design and Analysis of Gauge R&R Studies*, SIAM, 2005.
- D. J. Wheeler, R. W. Lyday, *Evaluating the Measurement Process*, SPC Press.
- ISO 22514-7 : *Aptitude des processus de mesure*.
