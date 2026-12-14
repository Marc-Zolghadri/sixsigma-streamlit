# Concepts de base

## À quoi sert cet outil ?

L'**AMDE** (Analyse des Modes de Défaillance et de leurs Effets, en anglais *FMEA*) est une méthode pour **anticiper ce qui peut mal tourner** dans un produit ou un procédé, et décider **par quoi commencer**.

Pour chaque étape du procédé, l'équipe se demande :

1. **Comment** l'étape peut-elle échouer ? (le **mode** de défaillance)
2. **Qu'est-ce que cela provoque ?** (l'**effet**)
3. **Pourquoi** cela arrive-t-il ? (la **cause**)
4. **Comment** le détecte-t-on aujourd'hui ? (le **contrôle actuel**)

Elle note ensuite trois critères de 1 à 10, puis calcule un indice de priorité.

## Les trois notes

| Note | Question | 1 signifie… | 10 signifie… |
|---|---|---|---|
| **G – Gravité** | L'effet est-il grave pour le client ? | effet sans importance | danger pour la sécurité, non-respect d'une loi |
| **O – Occurrence** | La cause arrive-t-elle souvent ? | presque jamais | presque à chaque fois |
| **D – Détection** | Le contrôle actuel détecte-t-il le problème avant le client ? | détection certaine | aucune chance de détection |

**Attention** : pour la détection, une note **élevée** est **mauvaise** (le défaut passe sans être vu).

## L'indice de priorité (IPR)

IPR = G × O × D. Il va de 1 à 1 000. On traite d'abord les modes à IPR élevé.

**Règle importante** : une **gravité de 9 ou 10** se traite en priorité, quel que soit l'IPR. Un défaut rare mais dangereux ne doit pas attendre.

## Un exemple simple

| Mode | G | O | D | IPR |
|---|---|---|---|---|
| Diamètre hors tolérance non détecté | 8 | 4 | 6 | 192 |
| Rugosité trop forte | 6 | 6 | 7 | 252 |
| Fissure de la pièce | 10 | 2 | 4 | 80 |

- La rugosité a l'IPR le plus élevé : elle est traitée en premier.
- La fissure a un IPR faible, mais une gravité de 10 : elle est **aussi** prioritaire.

## Comment réduire l'IPR

| Action | Note qui baisse | Exemple |
|---|---|---|
| Supprimer ou maîtriser la cause | Occurrence | Changer la plaquette toutes les 170 pièces. |
| Améliorer le contrôle | Détection | Mesurer la rugosité en ligne, ajouter un détrompeur. |
| Changer la conception | Gravité | Seule action qui réduit la gravité. |

Il vaut mieux **prévenir** (baisser O) que **détecter** (baisser D).

## Comment utiliser la page

1. Modifiez le tableau : une ligne par mode de défaillance. Ajoutez des lignes avec la ligne vide du bas.
2. Notez G, O et D de 1 à 10. Utilisez les **grilles de cotation** (en bas de page) pour noter de façon cohérente.
3. Réglez le **seuil d'IPR** qui déclenche une action.
4. Lisez le Pareto des IPR : les modes prioritaires sont en orange (IPR au-dessus du seuil, ou gravité ≥ 9).
5. Téléchargez le tableau.

## Erreurs fréquentes

- Faire l'AMDE seul : il faut une équipe qui connaît le procédé.
- Noter sans grille : les notes deviennent arbitraires.
- Ne regarder que l'IPR et oublier la gravité.
- Remplir l'AMDE une fois et ne plus la mettre à jour.

## Pour résumer

- L'AMDE anticipe les défaillances et les classe.
- IPR = Gravité × Occurrence × Détection.
- Une gravité de 9 ou 10 est toujours prioritaire.

# Pour aller plus loin

## 1. Origine et normes

L'AMDE (FMEA) est formalisée par l'armée américaine (MIL-P-1629, 1949), puis utilisée par la NASA (programme Apollo) et l'industrie automobile (Ford, années 1970). Les références actuelles sont l'IEC 60812 et le manuel **AIAG-VDA FMEA** (2019).

## 2. Types d'AMDE

- **AMDE produit (DFMEA)** : défaillances de la conception.
- **AMDE procédé (PFMEA)** : défaillances de fabrication ou d'assemblage.
- **AMDEC** : ajout de la **criticité**, notion surtout utilisée en sûreté de fonctionnement.

## 3. Limites mathématiques de l'IPR

L'IPR multiplie trois notes **ordinales** : leurs écarts n'ont pas de sens arithmétique (passer de 2 à 4 n'est pas « deux fois plus grave »). Conséquences :

- des combinaisons très différentes donnent le même IPR : $10 \times 2 \times 5 = 4 \times 5 \times 5 = 100$ ;
- l'IPR ne prend que 120 valeurs distinctes entre 1 et 1 000, très inégalement réparties ;
- une petite variation d'une note peut modifier fortement le classement.

Pour ces raisons, le manuel AIAG-VDA (2019) remplace l'IPR par la **priorité d'action** (*Action Priority*, AP) : une table qui donne la priorité haute, moyenne ou basse selon la combinaison (G, O, D), avec un poids dominant pour la gravité, puis l'occurrence, puis la détection.

## 4. Lien avec DMAIC

- **Define / Measure** : l'AMDE aide à repérer les caractéristiques critiques.
- **Analyze** : les causes à fort IPR deviennent des hypothèses à vérifier par les données (tests, régression).
- **Improve** : les actions sont planifiées et les notes recalculées.
- **Control** : les contrôles retenus alimentent le **plan de surveillance**.

## 5. Méthodes voisines

- **Arbre de défaillance** (FTA) : démarche descendante, de l'événement redouté vers les causes combinées par des portes ET / OU, avec calcul de probabilités.
- **HAZOP** : analyse des dérives de paramètres dans les procédés continus.
- **Matrice causes-effets** : pondère les entrées du procédé selon leur influence sur les sorties clés.

## Références

- AIAG & VDA, *FMEA Handbook*, 1ʳᵉ éd., 2019.
- IEC 60812:2018, *Analyse des modes de défaillance et de leurs effets (AMDE et AMDEC)*.
- D. H. Stamatis, *Failure Mode and Effect Analysis: FMEA from Theory to Execution*, ASQ Quality Press.
- Q. Brook, *Lean Six Sigma & Minitab*, OPEX Resources (FMEA).
