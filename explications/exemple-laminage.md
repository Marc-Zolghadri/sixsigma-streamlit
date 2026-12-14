# Concepts de base

## À quoi sert cette page ?

Cette page est un **exercice guidé** sur un procédé simulé : le laminage d'une tôle d'acier. Elle montre, avec un cas concret, pourquoi un plan d'expériences est plus efficace que des essais au hasard ou un facteur à la fois.

## Le procédé simulé

Trois facteurs influencent la réponse :

| Facteur | Plage |
|---|---|
| Température | 800 à 900 °C |
| Pression | 1 500 à 1 750 kN |
| Lubrifiant | A ou B |

Le simulateur ajoute un **bruit de mesure** réglable : comme dans un vrai atelier, deux essais identiques ne donnent pas exactement le même résultat.

## Déroulement conseillé

1. **Onglet « Réaliser des essais au simulateur »** : essayez de trouver le meilleur réglage en changeant un facteur à la fois. Comptez vos essais. Demandez-vous si vous savez vraiment si la température a un effet, et si cet effet dépend du lubrifiant.
2. **Onglet « Lancer le plan complet »** : lancez un plan 2³ avec 2 répétitions. Le plan fait 16 essais.
3. Analysez le plan sur la page **2. Analyser**, puis visualisez-le sur la page **3. Graphiques**.
4. Comparez : nombre d'essais, certitude sur les effets, découverte des interactions.

## Ce que vous devez observer

- Avec un facteur à la fois, on fait vite beaucoup d'essais sans conclusion claire, car le bruit masque les petits effets.
- Le plan complet estime chaque effet avec **tous** les essais : il est plus précis pour le même nombre d'essais.
- Le plan révèle les **interactions** (par exemple, l'effet de la température dépend du lubrifiant), que la méthode un facteur à la fois ne voit pas.

## Pour résumer

- Un plan organisé donne plus d'information avec moins d'essais.
- Le bruit de mesure impose de répéter les essais et de faire des tests.
- Les interactions ne se voient qu'en faisant varier plusieurs facteurs ensemble.

# Pour aller plus loin

## 1. Pourquoi simuler ?

Un simulateur permet de connaître la **vérité** (le modèle qui génère les données). On peut alors vérifier si l'analyse retrouve les vrais effets, et voir l'influence du bruit et du nombre de répétitions. C'est une démarche classique d'enseignement des plans d'expériences (par exemple le « *statapult* » ou l'hélicoptère en papier de G. Box).

## 2. Précision comparée

Avec un bruit d'écart-type $\sigma$ et $N$ essais :

- plan factoriel : chaque effet a un écart-type $2\sigma/\sqrt N$ ;
- un facteur à la fois, avec $n$ répétitions à chacun des deux niveaux d'un facteur : écart-type $\sigma\sqrt{2/n}$ pour **cet** effet seulement, et chaque facteur demande ses propres essais.

Pour 3 facteurs et 16 essais, le plan donne chaque effet avec un écart-type de $0{,}5\sigma$. Pour la même précision, la méthode un facteur à la fois demande 8 essais à chaque niveau : avec un point de départ commun, au moins $8 + 3\times 8 = 32$ essais, soit deux fois plus, sans estimer aucune interaction.

## 3. Effet du bruit

Augmentez le bruit dans le simulateur : les petits effets deviennent non significatifs. La puissance de détection d'un effet $\Delta$ dépend de $\Delta\sqrt N/(2\sigma)$ : doubler le bruit demande quatre fois plus d'essais pour la même puissance.

## Références

- G. E. P. Box, « Teaching engineers experimental design with a paper helicopter », *Quality Engineering*, 4 (1992).
- G. E. P. Box, J. S. Hunter, W. G. Hunter, *Statistics for Experimenters*, Wiley.
