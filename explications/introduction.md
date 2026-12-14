# Concepts de base

## À quoi sert cette page ?

Cette page présente les **plans d'expériences** (en anglais *Design of Experiments*, DOE). Un plan d'expériences est une façon **organisée** de faire des essais pour savoir quels réglages influencent un résultat, et comment.

## Pourquoi ne pas changer un facteur à la fois ?

La méthode habituelle consiste à changer **un facteur à la fois** (en anglais *OFAT*) : on règle la température, puis la pression, puis le lubrifiant…

Cette méthode a deux défauts :

1. Elle demande **beaucoup d'essais** pour une information limitée.
2. Elle **ne voit pas les interactions** : quand l'effet d'un facteur dépend du réglage d'un autre, elle peut s'arrêter sur un mauvais réglage.

Un plan d'expériences fait varier **plusieurs facteurs en même temps**, selon une grille précise. Chaque essai sert à estimer **tous** les effets.

## Les mots à connaître

| Mot | Signification | Exemple |
|---|---|---|
| **Réponse (Y)** | Le résultat mesuré. | Rugosité Ra. |
| **Facteur (X)** | Un paramètre que l'on fait varier volontairement. | Vitesse de coupe. |
| **Niveau** | Une valeur testée du facteur. | 180 et 240 m/min. |
| **Facteur quantitatif / qualitatif** | Mesurable (vitesse) / catégorie (type de lubrifiant). | |
| **Essai** | Une combinaison de niveaux, réalisée et mesurée. | 240 m/min, avance 0,08, émulsion. |
| **Effet principal** | Variation moyenne de la réponse quand un facteur passe de son niveau bas à son niveau haut. | |
| **Interaction** | L'effet d'un facteur dépend du niveau d'un autre facteur. | La vitesse n'aide que si l'avance est faible. |
| **Répétition** | Refaire le même essai pour mesurer le bruit. | |
| **Randomisation** | Faire les essais dans un ordre tiré au hasard. | |

## Une image pour comprendre l'interaction

Le sel et le sucre dans un gâteau :

- un peu de sel améliore le goût ;
- un peu de sucre améliore le goût ;
- mais beaucoup de sel **et** beaucoup de sucre ensemble donnent un mauvais gâteau.

L'effet du sel **dépend** de la quantité de sucre : c'est une interaction. En changeant un ingrédient à la fois, on ne la verrait pas.

## La démarche en 6 étapes

1. **Définir l'objectif** et la réponse à mesurer (avec un moyen de mesure fiable).
2. **Choisir les facteurs** et leurs niveaux, avec les personnes qui connaissent le procédé.
3. **Choisir le plan** (par exemple factoriel complet 2ᵏ), le nombre de répétitions et les points centraux.
4. **Réaliser les essais** dans un ordre aléatoire, en notant tout incident.
5. **Analyser** : effets, interactions, modèle, résidus.
6. **Confirmer** par des essais au réglage choisi, puis mettre en œuvre.

## Comment utiliser la page

- Onglet **Pourquoi un plan ?** : un procédé simulé compare la méthode « un facteur à la fois » et un plan. Faites varier la force de l'interaction.
- Onglet **Vocabulaire** : les termes du domaine.
- Onglet **La démarche** : les étapes détaillées.
- Onglet **Les plans de cette section** : les pages Construire, Analyser, Graphiques et l'exemple guidé.

## Pour résumer

- Un plan d'expériences fait varier plusieurs facteurs à la fois, de façon organisée.
- Il estime les effets **et les interactions** avec peu d'essais.
- La randomisation et les répétitions protègent contre les fausses conclusions.

# Pour aller plus loin

## 1. Origine

R. A. Fisher développe les plans d'expériences dans les années 1920 à la station agronomique de Rothamsted (*The Design of Experiments*, 1935). Il introduit les trois principes fondamentaux : **randomisation**, **répétition** et **blocage**. G. Box et ses collaborateurs les étendent à l'industrie (surfaces de réponse, 1951). G. Taguchi les popularise au Japon pour la conception robuste.

## 2. Efficacité par rapport à OFAT

Dans un plan factoriel $2^k$ avec $N$ essais, chaque effet est estimé par une différence de deux moyennes de $N/2$ essais :

$$\operatorname{Var}(\hat E) = \frac{4\sigma^2}{N}.$$

**Tous** les essais servent à estimer **chaque** effet. Pour obtenir la même précision sur $k$ effets en changeant un facteur à la fois, il faut environ $k$ fois plus d'essais ; et les interactions restent inestimables.

## 3. Interaction et modèle

Pour deux facteurs codés $x_1, x_2 \in \{-1;+1\}$ :

$$y = \beta_0 + \beta_1x_1 + \beta_2x_2 + \beta_{12}x_1x_2 + \varepsilon.$$

L'effet de $x_1$ vaut $2(\beta_1 + \beta_{12}x_2)$ : il dépend de $x_2$ dès que $\beta_{12} \ne 0$. Une démarche OFAT qui fixe $x_2$ au mauvais niveau peut conclure que $x_1$ n'a pas d'effet, ou un effet de signe contraire.

## 4. Principes de Fisher

- **Randomisation** : rend les erreurs indépendantes de l'ordre des essais ; protège contre une dérive non contrôlée (usure, température) qui serait confondue avec un effet. Elle justifie aussi les tests de signification.
- **Répétition** : estime la variance de l'erreur $\sigma^2$ ; une *vraie* répétition refait tout l'essai (réglage compris), et non seulement la mesure.
- **Blocage** : regroupe les essais en blocs homogènes (jour, lot de matière) pour retirer cette source de variation de l'erreur.

## 5. Principes empiriques qui justifient les plans fractionnaires

- **Hiérarchie** : les effets principaux sont en général plus grands que les interactions d'ordre 2, elles-mêmes plus grandes que celles d'ordre 3.
- **Parcimonie (sparsité)** : peu de facteurs ont un effet important.
- **Hérédité** : une interaction importante concerne en général des facteurs dont les effets principaux sont importants.

## Références

- R. A. Fisher, *The Design of Experiments*, Oliver & Boyd, 1935.
- G. E. P. Box, J. S. Hunter, W. G. Hunter, *Statistics for Experimenters*, 2ᵉ éd., Wiley, 2005.
- D. C. Montgomery, *Design and Analysis of Experiments*, Wiley.
- J. Goupy, L. Creighton, *Introduction aux plans d'expériences*, Dunod.
