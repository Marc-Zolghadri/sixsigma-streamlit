# Concepts de base

## À quoi sert cet outil ?

Cet outil exprime la qualité d'un procédé en **niveau sigma**. Il convertit dans les deux sens :

- des défauts observés (ou un taux de défauts, ou un rendement) **vers** un niveau sigma ;
- un niveau sigma **vers** un nombre de défauts par million (PPM ou DPMO).

Le niveau sigma est une échelle commune pour comparer des procédés très différents : usinage, saisie de commandes, livraison…

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Unité** | Ce qui est produit : une pièce, une facture, une commande. |
| **Défaut** | Une non-conformité. Une unité peut avoir plusieurs défauts. |
| **Opportunité** | Une occasion de faire un défaut sur une unité (une cote, un champ de formulaire). |
| **DPU** | Défauts par unité : défauts / unités. |
| **DPMO** | Défauts par million d'opportunités. |
| **PPM** | Parties (unités défectueuses) par million. |
| **Rendement** | Pourcentage d'unités ou d'opportunités sans défaut. |
| **Z** | Distance entre la moyenne et la limite, en nombre d'écarts-types. |

## Le tableau à retenir

| Niveau sigma | DPMO (avec le décalage de 1,5 σ) | Rendement |
|---|---|---|
| 2 | 308 538 | 69,1 % |
| 3 | 66 807 | 93,3 % |
| 4 | 6 210 | 99,38 % |
| 5 | 233 | 99,977 % |
| 6 | 3,4 | 99,99966 % |

Passer de 3 à 4 sigma divise les défauts par environ 10. Passer de 4 à 6 sigma les divise par environ 1 800.

## Un exemple simple

On contrôle 500 cartes électroniques. Chaque carte a 4 opportunités de défaut. On trouve 25 défauts.

1. Nombre total d'opportunités : 500 × 4 = 2 000.
2. DPMO = 25 / 2 000 × 1 000 000 = **12 500**.
3. Le niveau sigma correspondant est d'environ **3,74** (avec le décalage de 1,5 σ).

## Comment utiliser la page

- Onglet **Depuis des défauts observés** : saisissez soit les défauts, les unités et les opportunités, soit un PPM / DPMO, soit un rendement. La page calcule le niveau sigma.
- Onglet **Depuis un niveau sigma** : saisissez un niveau sigma. La page donne les PPM attendus. Cochez « deux queues » pour un procédé centré sans décalage.
- Onglet **Table de référence** : le tableau complet des correspondances.

## Le décalage de 1,5 σ

Par convention, le niveau sigma « court terme » vaut le Z « long terme » plus 1,5. Cette convention suppose que la moyenne d'un procédé bouge d'environ 1,5 écart-type à long terme. C'est pourquoi « 6 sigma » correspond à 3,4 défauts par million, et non à 0,002.

## Erreurs fréquentes

- Gonfler le nombre d'opportunités pour obtenir un meilleur niveau sigma. Ne comptez que les opportunités réelles et contrôlées.
- Comparer des niveaux sigma calculés avec et sans le décalage de 1,5 σ.
- Calculer un niveau sigma à partir de zéro défaut observé : il faut plus de données.

## Pour résumer

- Le niveau sigma ramène tous les procédés à une même échelle.
- 6 sigma = 3,4 défauts par million d'opportunités (convention du décalage de 1,5 σ).
- Comptez honnêtement les opportunités.

# Pour aller plus loin

## 1. De la proportion à Z

Soit $p$ la proportion de défauts (par opportunité ou par unité). Le **Z long terme** est le quantile normal correspondant :

$$Z_{LT} = \Phi^{-1}(1-p), \qquad \text{niveau sigma} = Z_{ST} = Z_{LT} + 1{,}5.$$

Inversement, $p = 1 - \Phi(Z_{ST} - 1{,}5)$. Pour $Z_{ST} = 6$ : $p = 1-\Phi(4{,}5) = 3{,}4 \times 10^{-6}$.

L'option « deux queues, procédé centré, sans décalage » calcule $p = 2\,[1-\Phi(Z)]$ : pour $Z = 6$, on obtient 0,002 PPM. C'est le cas d'un procédé parfaitement centré avec $C_p = 2$.

## 2. Origine du décalage de 1,5 σ

Le décalage vient de Motorola (Bill Smith, Mikel Harry, années 1980). Il s'appuie sur des observations empiriques de dérive des moyennes et sur des raisonnements d'empilement de tolérances. Plusieurs auteurs (Wheeler, notamment) le critiquent : sa valeur n'est pas universelle et dépend de la façon dont le procédé est surveillé. Avec une carte $\bar X$ à sous-groupes de 4, un décalage de 1,5 σ est détecté rapidement : il ne devrait pas persister. Il faut donc toujours préciser la convention utilisée.

## 3. Rendements

- **Rendement par opportunité** : $1 - \mathrm{DPO}$.
- **Rendement au premier passage (FPY)** d'une étape : part des unités sans défaut, avant retouche.
- **Rendement cumulé (RTY)** d'un processus en $k$ étapes : $RTY = \prod_{j} FPY_j$. Il révèle « l'usine cachée » (retouches internes non visibles dans le rendement final).
- Avec l'hypothèse de défauts répartis selon une loi de Poisson : $FPY \approx e^{-DPU}$.

## 4. Incertitude sur le niveau sigma

Le DPMO est une proportion estimée. Avec $D$ défauts observés, un intervalle de confiance exact (Poisson) sur le nombre moyen de défauts est

$$\left[\tfrac12\chi^2_{\alpha/2;\,2D} ;\ \tfrac12\chi^2_{1-\alpha/2;\,2D+2}\right].$$

Avec 0 défaut sur $N$ opportunités, la borne supérieure à 95 % vaut environ $3/N$ (« règle de trois ») : il faut au moins un million d'opportunités sans défaut pour montrer un niveau proche de 6 sigma.

## 5. Limites de l'indicateur

Le niveau sigma suppose implicitement un modèle normal et une définition stable des opportunités. Pour une caractéristique mesurée, une étude de capabilité ($P_{pk}$, PPM attendus) est plus informative qu'un comptage de défauts.

## Références

- M. J. Harry, R. Schroeder, *Six Sigma: The Breakthrough Management Strategy*, Doubleday, 2000.
- D. J. Wheeler, *The Six Sigma Practitioner's Guide to Data Analysis*, SPC Press.
- ISO 13053-2 : *Six Sigma — Partie 2 : outils et techniques*.
