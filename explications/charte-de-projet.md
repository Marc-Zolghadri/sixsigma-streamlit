# Concepts de base

## À quoi sert cet outil ?

La **charte de projet** est le document de départ d'un projet Six Sigma. Elle tient sur **une page**. Elle répond à cinq questions :

1. **Quel est le problème ?**
2. **Quel résultat voulons-nous, et pour quand ?**
3. **Qu'est-ce qui est dans le projet, et qu'est-ce qui n'y est pas ?**
4. **Qui travaille sur le projet ?**
5. **Quelles sont les étapes et les dates ?**

La charte est un **contrat** entre l'équipe et la direction (le sponsor). Elle évite les malentendus et les projets qui grossissent sans fin.

## Les rubriques de la charte

| Rubrique | Ce qu'il faut écrire | Exemple |
|---|---|---|
| **Titre** | Court et précis. | Réduire les rebuts d'alésage sur le tour T2. |
| **Énoncé du problème** | Un fait mesuré : quoi, où, depuis quand, combien. **Ni cause, ni solution.** | De janvier à mars, 6,7 % des chemises alésées sur T2 sont hors tolérance. |
| **Objectif (SMART)** | Un résultat chiffré, avec une échéance. | Moins de 1 % de hors-tolérance d'ici fin juin, sur 4 semaines. |
| **Indicateur Y** | La grandeur qui mesure le succès. | Taux de pièces hors tolérance (%). |
| **Enjeux et gains** | Pourquoi c'est important : coût, client, sécurité. | 160 pièces rebutées par mois, soit environ 7 k€ par mois. |
| **Périmètre** | Ce qui est inclus et ce qui est exclu. | Inclus : alésage de finition sur T2. Exclu : fonderie, autres machines. |
| **Équipe** | Le sponsor, le pilote, les membres et leur rôle. | Sponsor : directeur d'usine. Pilote : Green Belt. Membres : régleur, opérateurs, métrologue. |
| **Planning** | Une date par phase DMAIC. | Define : semaine 2 ; Measure : semaine 5… |

## Un objectif SMART

| Lettre | Sens | Question à se poser |
|---|---|---|
| **S** | Spécifique | L'objectif vise-t-il un problème précis ? |
| **M** | Mesurable | Peut-on le mesurer avec un chiffre ? |
| **A** | Atteignable | Est-il réaliste avec les moyens disponibles ? |
| **R** | Réaliste / pertinent | Contribue-t-il à un enjeu de l'entreprise ou du client ? |
| **T** | Temporel | A-t-il une date de fin ? |

« Améliorer la qualité » n'est pas SMART. « Ramener le taux de rebut de 6,7 % à moins de 1 % d'ici le 30 juin » est SMART.

## Comment utiliser la page

1. Remplissez chaque champ, dans l'ordre.
2. Relisez l'énoncé du problème : il ne doit contenir ni cause supposée, ni solution.
3. Vérifiez que l'objectif est SMART.
4. Téléchargez la charte : les informations restent dans votre navigateur uniquement pendant la session.

## Erreurs fréquentes

- Écrire une solution à la place du problème (« Acheter un nouveau tour »).
- Désigner un coupable (« Les opérateurs règlent mal ») : c'est une cause supposée, à vérifier en phase Analyze.
- Choisir un périmètre trop large (« toute l'usine »).
- Oublier les personnes qui connaissent le procédé (opérateurs, régleurs) dans l'équipe.
- Ne pas faire valider la charte par le sponsor.

## Pour résumer

- La charte cadre le projet sur une page.
- Le problème est un **fait mesuré**. L'objectif est **SMART**.
- Le périmètre protège l'équipe contre un projet sans fin.

# Pour aller plus loin

## 1. Place de la charte dans DMAIC

La charte est le principal livrable de la phase **Define**, avec la voix du client (VOC), l'arbre des CTQ (*Critical To Quality*) et la cartographie SIPOC (*Suppliers, Inputs, Process, Outputs, Customers*). Elle est révisée aux revues de phase (*tollgates*) : les données de Measure peuvent conduire à corriger le problème, l'objectif ou le périmètre.

## 2. Formuler le problème avec des données

Un bon énoncé relie un **indicateur Y** mesurable, une **référence** (spécification, objectif, historique) et un **écart**. On utilise souvent une ligne de base (*baseline*) sur une période représentative, et l'on vérifie que l'indicateur est mesuré de façon fiable (voir **Gage R&R**). On l'exprime aussi en coût de non-qualité (COPQ) : coûts de défaillance interne (rebuts, retouches), externe (retours, garanties, pénalités), d'évaluation (contrôle) et de prévention (modèle PAF de Feigenbaum).

## 3. Fixer l'objectif

Méthodes usuelles pour chiffrer l'objectif :

- **Benchmark** : meilleur niveau atteint en interne ou chez un concurrent.
- **Réduction de l'écart** : par exemple réduire de 50 % l'écart entre la ligne de base et l'idéal.
- **Capabilité visée** : par exemple $P_{pk} \ge 1{,}33$, ce qui correspond à environ 63 PPM pour un procédé centré.

L'arbre **Y = f(X)** guide le choix : l'objectif porte sur Y ; le projet cherchera ensuite les X qui le pilotent.

## 4. Périmètre et taille du projet

Un projet Green Belt dure typiquement 3 à 6 mois. Le diagramme « dans le cadre / hors cadre » (*in-frame / out-of-frame*) et un Pareto de la ligne de base aident à concentrer le projet sur le problème le plus coûteux. Un périmètre trop large dilue l'effort ; un périmètre trop étroit ne justifie pas l'investissement.

## 5. Gouvernance

- **Sponsor (Champion)** : fournit les ressources, lève les obstacles, valide les revues de phase.
- **Propriétaire du processus** : reprend le procédé amélioré en phase Control.
- **Pilote (Green ou Black Belt)** : conduit la démarche et les analyses.
- **Contrôle de gestion** : valide le chiffrage des gains.

## Références

- G. Eckes, *The Six Sigma Revolution*, Wiley.
- Q. Brook, *Lean Six Sigma & Minitab*, OPEX Resources (phase Define).
- A. V. Feigenbaum, *Total Quality Control*, McGraw-Hill (modèle des coûts de la qualité).
- ISO 13053-1 : *Méthodes quantitatives dans l'amélioration des processus — Six Sigma — Partie 1 : méthodologie DMAIC*.
