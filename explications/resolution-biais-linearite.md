# Concepts de base

## À quoi sert cet outil ?

Un moyen de mesure doit avoir trois qualités. Cette page vérifie chacune, dans un onglet séparé :

| Qualité | Question | Onglet |
|---|---|---|
| **Résolution** | L'instrument voit-il des écarts assez petits ? | Résolution |
| **Justesse** (absence de biais) | L'instrument donne-t-il, en moyenne, la bonne valeur ? | Biais (justesse) |
| **Linéarité** | Cette justesse est-elle la même pour les petites et les grandes valeurs ? | Linéarité |

La **répétabilité** et la **reproductibilité** sont étudiées dans la page **Gage R&R**.

## Une image pour comprendre

Imaginez une balance de cuisine.

- **Résolution** : elle affiche le poids au gramme près, ou seulement aux 10 grammes près ?
- **Biais** : avec un poids étalon de 1 kg, elle affiche en moyenne 1,020 kg. Elle a un biais de +20 g.
- **Linéarité** : elle est juste pour 100 g, mais affiche +50 g de trop pour 5 kg. Son biais change avec la charge.

## 1. Résolution

La **résolution** est le plus petit écart que l'instrument peut afficher (par exemple 0,01 mm pour un pied à coulisse).

**Règle du dixième** : la résolution doit être au plus égale au dixième de la tolérance (ou de la variation du procédé).
Exemple : tolérance de 0,04 mm → résolution maximale de 0,004 mm. Un pied à coulisse au 0,01 mm ne convient pas.

**Ce que fait la page** : plusieurs pièces sont mesurées plusieurs fois. La page trace la moyenne et l'étendue de chaque pièce. La résolution est **insuffisante** si :

- plus d'un quart des étendues sont nulles (l'instrument lit toujours la même valeur), ou
- moins de 5 valeurs différentes d'étendue sont possibles sous la limite de la carte R.

Ici, il est **normal** que des moyennes sortent des limites de la carte X̄ : on veut que l'instrument distingue les pièces.

## 2. Biais (justesse)

Le **biais** est l'écart entre la moyenne des lectures et la valeur vraie d'un **étalon**.

**Comment faire** : mesurez le même étalon au moins 10 fois. Saisissez sa valeur de référence. La page calcule le biais et fait un test pour savoir s'il est **significatif**.

- **Biais significatif** : l'instrument lit trop haut ou trop bas. Il faut le régler (étalonner) ou corriger les lectures.
- **Biais non significatif** : rien ne montre que l'instrument est faux sur cette valeur.

Si vous indiquez la tolérance, la page exprime aussi le biais en % de la tolérance.

## 3. Linéarité

La **linéarité** vérifie que le biais reste le même sur toute la plage d'utilisation.

**Comment faire** : choisissez environ 5 étalons répartis sur la plage (petites, moyennes et grandes valeurs). Mesurez chacun 10 à 12 fois. La page trace le biais en fonction de la valeur de référence, avec une droite de régression.

- **Pente significative** : le biais change avec la taille mesurée. Il y a un problème de linéarité.
- **Pente non significative** : le biais ne dépend pas de la taille. Vérifiez quand même que ce biais moyen est proche de 0.

## Erreurs fréquentes

- Utiliser un étalon dont la valeur n'est pas connue avec précision (il doit être au moins 4 à 10 fois plus précis que l'instrument).
- Mesurer l'étalon seulement 2 ou 3 fois.
- Étudier la linéarité avec un seul étalon.
- Confondre **justesse** (biais) et **fidélité** (répétabilité) : un instrument peut être fidèle mais faux, ou juste en moyenne mais très dispersé.

## Pour résumer

- Résolution : l'instrument doit voir des écarts dix fois plus petits que la tolérance.
- Biais : la moyenne des lectures d'un étalon doit égaler sa valeur de référence.
- Linéarité : le biais doit rester le même sur toute la plage.

# Pour aller plus loin

## 1. Vocabulaire international (VIM)

- **Justesse** : étroitesse de l'accord entre la moyenne d'un nombre infini de mesures et la valeur de référence. Son défaut est le **biais** (erreur systématique).
- **Fidélité** : étroitesse de l'accord entre des mesures répétées. Son défaut est l'**erreur aléatoire** (répétabilité, reproductibilité).
- **Exactitude** : combinaison des deux.

On modélise une lecture par $y = x + b(x) + \varepsilon$, où $x$ est la valeur vraie, $b(x)$ le biais (éventuellement fonction de $x$) et $\varepsilon \sim \mathcal N(0,\sigma^2_{répét})$.

## 2. Résolution et quantification

Un instrument de résolution $\Delta$ arrondit les valeurs. Si la variation réelle est grande devant $\Delta$, l'erreur d'arrondi est approximativement uniforme sur $[-\Delta/2 ;\ \Delta/2]$, de variance $\Delta^2/12$ (correction de Sheppard). Si la variation est du même ordre que $\Delta$, les étendues prennent peu de valeurs et la carte R devient discrète : $\bar R$ est mal estimé.

**Règle de Wheeler** : la LCS de la carte R doit laisser au moins 5 valeurs possibles de R, soit $\lfloor LCS_R/\Delta\rfloor + 1 \ge 5$. La page applique aussi la règle d'au plus 25 % d'étendues nulles.

## 3. Test du biais

Avec $n$ lectures d'un étalon de valeur $x_{ref}$ :

$$b = \bar y - x_{ref}, \qquad t = \frac{b}{s/\sqrt n} \sim t_{n-1} \text{ sous } H_0 : b = 0,$$

$$\text{IC}_{1-\alpha}(b) = b \pm t_{1-\alpha/2;\,n-1}\,\frac{s}{\sqrt n}.$$

Le manuel MSA de l'AIAG accepte le biais si 0 est dans cet intervalle. Il recommande aussi de vérifier la stabilité des lectures (carte I-MR) et la normalité.

**Mesure destructive** : on ne peut pas remesurer une même pièce. On compare deux échantillons d'un même lot homogène, l'un mesuré avec l'instrument à étudier, l'autre avec un instrument de référence : test de deux moyennes pour le biais, test F pour la dispersion.

## 4. Étude de linéarité

On régresse le biais sur la valeur de référence :

$$b_{ij} = a + c\,x_{ref,i} + e_{ij}.$$

- Un test $t$ sur la pente $c$ vérifie la linéarité ($H_0 : c = 0$).
- **Linéarité** (AIAG) $= |c| \times$ variation du procédé ($6\sigma$) ; **% linéarité** $= 100\,|c|$.
- Le manuel AIAG trace aussi l'intervalle de confiance de la droite : la droite $b = 0$ doit rester à l'intérieur sur toute la plage.

Une pente non nulle vient souvent d'un **défaut de gain** (étalonnage à un seul point, ressort usé, coefficient de dilatation). Un biais constant non nul vient plutôt d'un **défaut de zéro**.

## 5. Incertitude de mesure

Les normes d'étalonnage (ISO/IEC Guide 98-3, « GUM ») combinent toutes les sources (résolution, répétabilité, biais résiduel, température, étalon) en une **incertitude composée** $u_c$, puis une **incertitude élargie** $U = k\,u_c$ (souvent $k = 2$). L'ISO 14253-1 fixe les règles de décision de conformité en tenant compte de $U$.

## Références

- AIAG, *Measurement Systems Analysis (MSA) Reference Manual*, 4ᵉ éd.
- JCGM 200:2012, *Vocabulaire international de métrologie (VIM)*.
- JCGM 100:2008 (GUM), *Évaluation des données de mesure — Guide pour l'expression de l'incertitude de mesure*.
- D. J. Wheeler, *EMP III: Evaluating the Measurement Process*, SPC Press.
- ISO 14253-1 : *Spécification géométrique des produits — Vérification par la mesure*.
