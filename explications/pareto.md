# Concepts de base

## À quoi sert cet outil ?

Le diagramme de Pareto montre **quelles catégories de problèmes comptent le plus**. Il classe les catégories de la plus fréquente à la moins fréquente, et trace le pourcentage cumulé.

Il aide à choisir **où agir en premier**. Souvent, quelques catégories expliquent la majorité des problèmes. C'est la « règle des 80/20 » : environ 20 % des causes produisent environ 80 % des effets.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Catégorie** | Type de problème : type de défaut, machine, client, équipe… |
| **Effectif** | Nombre de cas dans une catégorie. On peut aussi utiliser un coût ou une durée. |
| **Pourcentage cumulé** | Part du total couverte par une catégorie et toutes celles placées avant elle. |
| **Peu nombreux mais vitaux** | Les premières catégories, qui expliquent l'essentiel des cas. |
| **Stratification** | Tracer un Pareto séparé pour chaque groupe (par exemple par machine ou par région). |

## Un exemple simple

Un service qualité reçoit 200 réclamations clients :

| Type | Nombre | % cumulé |
|---|---|---|
| Retard de livraison | 74 | 37 % |
| Pièce non conforme | 52 | 63 % |
| Erreur de facturation | 28 | 77 % |
| Emballage abîmé | 18 | 86 % |
| Autres types | 28 | 100 % |

Quatre types sur sept expliquent 86 % des réclamations. Le projet commence par les retards et les pièces non conformes.

## En nombre ou en coût ?

Le Pareto en **nombre** et le Pareto en **coût** ne donnent pas toujours la même priorité.

- Un défaut fréquent peut coûter peu (une rayure légère).
- Un défaut rare peut coûter beaucoup (une pièce rejetée chez le client).

Pour un Pareto en coût, choisissez le format **Données résumées** : catégorie + colonne de coût. La page additionne les coûts de chaque catégorie, même si les données sont brutes (une ligne par cas).

## Comment utiliser la page

1. Choisissez le format :
   - **Données brutes** : une ligne par cas, avec une colonne de catégorie ;
   - **Données résumées** : une colonne de catégorie et une colonne d'effectif (ou de coût).
2. Choisissez la colonne des catégories (et des effectifs).
3. Si vous voulez, choisissez une colonne pour **stratifier** (par exemple Région).
4. Réglez le seuil des « peu nombreux mais vitaux » (80 % par défaut).
5. Regroupez si besoin les petites catégories dans « Autres ».
6. Lisez l'encadré : il indique combien de catégories atteignent le seuil.

## Comment lire le diagramme

- Les **barres** montrent l'effectif de chaque catégorie, de la plus grande à la plus petite.
- La **courbe** montre le pourcentage cumulé.
- Repérez le point où la courbe atteint environ 80 % : les catégories à gauche de ce point sont prioritaires.
- Une courbe qui monte **lentement**, avec des barres de hauteur voisine, signifie qu'il n'y a pas de priorité nette. Cherchez alors une autre façon de classer (par cause, par machine, par coût).

## Erreurs fréquentes

- Laisser une catégorie « Autres » ou « Divers » trop grosse : elle cache de l'information.
- Comparer des Pareto faits sur des périodes de durées différentes.
- Ne faire qu'un Pareto en nombre et oublier le coût ou la gravité.
- Confondre catégorie de **défaut** et **cause** du défaut. Un Pareto de défauts ne dit pas pourquoi ils arrivent.

## Pour résumer

- Le Pareto trie les problèmes et montre les priorités.
- Comparez le Pareto en nombre et en coût.
- La stratification révèle où se concentre le problème.

# Pour aller plus loin

## 1. Origine

Vilfredo Pareto (1896) observe qu'environ 20 % de la population italienne possède environ 80 % des terres. Joseph M. Juran (années 1940) généralise l'idée à la qualité sous le nom de principe des « *vital few and trivial many* » (quelques causes vitales, beaucoup de causes mineures) et lui donne le nom de Pareto.

## 2. Construction

Soit des catégories d'effectifs $n_1 \ge n_2 \ge \dots \ge n_k$, de total $N$. Le pourcentage cumulé de la catégorie $j$ est

$$C_j = \frac{100}{N}\sum_{i=1}^{j} n_i.$$

Les catégories « vitales » sont les $j^*$ premières, avec $j^* = \min\{j : C_j \ge \text{seuil}\}$. Le seuil de 80 % est une convention, pas une loi.

## 3. Lois de puissance

La règle des 80/20 apparaît quand la fréquence des catégories suit approximativement une **loi de puissance** (loi de Pareto, loi de Zipf) : la part de la $r$-ième catégorie est proportionnelle à $r^{-s}$. Pour une loi de Pareto continue d'indice $\alpha$, la part détenue par les 20 % les plus grands vaut $0{,}2^{1-1/\alpha}$ : on obtient 80 % pour $\alpha \approx 1{,}16$. Beaucoup de distributions de défauts ne suivent pas exactement cette loi. Le Pareto reste utile, mais le « 80/20 » n'est qu'un ordre de grandeur.

## 4. Robustesse du classement

Le rang des catégories est lui-même soumis au hasard. Si deux catégories ont des effectifs proches, l'ordre peut s'inverser d'un mois à l'autre. On peut vérifier qu'une différence entre deux catégories est réelle avec un test de proportions, ou suivre les effectifs dans le temps (carte c ou u par catégorie).

## 5. Pondération et Pareto à plusieurs niveaux

- **Pareto pondéré** : effectif × coût unitaire, ou effectif × gravité (rapprochement avec l'AMDE).
- **Pareto en cascade** : on refait un Pareto à l'intérieur de la première catégorie (par machine, puis par équipe, puis par référence) pour descendre vers un périmètre de projet précis.
- **Pareto avant / après** : deux Pareto sur la même échelle montrent l'effet d'une action.

## Références

- J. M. Juran, *Quality Control Handbook*, McGraw-Hill.
- K. Ishikawa, *Guide to Quality Control*, Asian Productivity Organization (les sept outils de base de la qualité).
- M. E. J. Newman, « Power laws, Pareto distributions and Zipf's law », *Contemporary Physics*, 46 (2005).
