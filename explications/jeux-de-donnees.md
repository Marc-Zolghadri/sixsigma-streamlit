# Concepts de base

## À quoi sert cette page ?

Cette page rassemble **tous les jeux de données** utilisés dans le cours, le cahier d'exercices et les études de cas. Elle permet de les **consulter** et de les **télécharger** au format Excel.

Les mêmes jeux sont proposés dans chaque outil du site (choix « Jeu de données du cours »).

## Comment sont organisés les jeux

- Un **jeu** correspond à un classeur (un fichier).
- Un classeur peut contenir plusieurs **feuilles**. Par exemple, les mêmes données « en colonnes » et « empilées », ou les données avant et après une amélioration.
- Les noms indiquent l'usage :
  - préfixe **ISAE-Supmeca-MZ-** (par exemple *ISAE-Supmeca-MZ-Capability-CD*) : jeux d'illustration du cours, propres à ISAE-Supméca ;
  - préfixes **EX1** à **EX5** : jeux du cahier d'exercices, un préfixe par chapitre DMAIC ;
  - préfixe **CENTAURE** : jeux de l'étude de cas Centaure ;
  - autres préfixes : travaux dirigés (par exemple MSPR).

## Deux formats de tableau à connaître

| Format | Description | Exemple |
|---|---|---|
| **En colonnes** | Une colonne par groupe. | Colonnes « Matin » et « Nuit ». |
| **Empilé** | Une colonne de valeurs et une colonne qui indique le groupe. | Colonne « Équipe » (Matin / Nuit) et colonne « Diamètre ». |

Le format empilé est le plus souple : il permet d'ajouter d'autres colonnes (date, machine, fournisseur) et de filtrer ou de stratifier.

## Comment utiliser la page

1. Tapez un mot dans la zone **Rechercher** (par exemple « capabilité », « SPC », « EX3 »).
2. Choisissez un fichier dans la liste.
3. Parcourez ses feuilles dans les onglets ; la taille de chaque feuille est indiquée.
4. Cliquez sur **Télécharger (Excel)** pour récupérer le classeur.

## Bonnes pratiques pour vos propres données

- Une ligne par observation, une colonne par variable.
- Une seule ligne d'en-tête, avec des noms clairs et l'unité entre parenthèses.
- Pas de cellules fusionnées, pas de lignes de total.
- Gardez l'**ordre de fabrication** et la **date** : ils servent aux cartes de contrôle et à la recherche de dérives.

## Pour résumer

- Tous les jeux du cours sont ici, consultables et téléchargeables.
- Le format empilé est le plus pratique pour l'analyse.

# Pour aller plus loin

## 1. Données « propres » (*tidy data*)

H. Wickham (2014) définit des données bien rangées par trois règles : chaque variable forme une colonne, chaque observation forme une ligne, chaque type d'unité d'observation forme une table. Ce format correspond au format empilé : il se prête directement à la stratification, aux graphiques par groupe et aux modèles statistiques.

## 2. Données simulées et données réelles

Les jeux EX et CENTAURE sont **simulés** à partir d'un modèle connu (avec des graines fixes, donc reproductibles). On y a placé volontairement des causes réelles (usure d'outil, dispersion d'une machine, effet d'un fournisseur) et de fausses pistes (équipe, température). Cette approche permet de vérifier qu'une analyse correcte retrouve les vraies causes. Les jeux historiques du cours proviennent de cas réels ou de manuels.

## 3. Traçabilité

Pour une analyse fiable, il faut connaître le **contexte de collecte** de chaque donnée : moyen de mesure, opérateur, date, lot. Sans ce contexte, une stratification ou une carte de contrôle est impossible, et un résultat ne peut pas être relié à une cause.

## Références

- H. Wickham, « Tidy Data », *Journal of Statistical Software*, 59 (2014).
- K. W. Broman, K. H. Woo, « Data Organization in Spreadsheets », *The American Statistician*, 72 (2018).
