# Concepts de base

## À quoi sert cet outil ?

Cet outil vous aide à **choisir le bon test statistique**. Vous répondez à quelques questions. La page affiche le test recommandé et un lien vers la page qui le calcule.

## Les quatre questions à se poser

1. **Que voulez-vous comparer ?**
   - une **position** (moyenne ou médiane) ;
   - une **dispersion** (variance, écart-type) ;
   - une **proportion** (données oui / non, conforme / non conforme) ;
   - une **relation** entre deux variables mesurées ;
   - la **forme** de la distribution (normalité).
2. **Combien de groupes ?** Un groupe face à une valeur cible, deux groupes, ou trois groupes et plus.
3. **Les données sont-elles à peu près normales ?** Ou bien chaque groupe a-t-il au moins 30 valeurs environ ?
4. **Les mesures sont-elles appariées ?** Les mêmes objets sont-ils mesurés deux fois ?

## Le tableau de décision

| Objectif | Un groupe | Deux groupes indépendants | Deux groupes appariés | Trois groupes ou plus |
|---|---|---|---|---|
| Position, données normales | Test t (une moyenne) | Test t de Welch | Test t apparié | ANOVA |
| Position, données non normales | Wilcoxon signé | Mann-Whitney | Wilcoxon signé (différences) | Kruskal-Wallis |
| Dispersion | Test du χ² (une variance) | Test F, Levene | — | Levene, Bartlett |
| Proportion | Test d'une proportion | Test de deux proportions | McNemar | Test du χ² d'indépendance |
| Relation entre deux variables continues | — | Corrélation et régression | | |
| Forme de la distribution | Test de normalité | | | |

## Données mesurées ou données oui / non ?

- Une **mesure** (diamètre en mm, temps en minutes) contient beaucoup d'information.
- Une donnée **oui / non** (conforme / non conforme) en contient peu.

Quand c'est possible, **mesurez** plutôt que de trier. Un test sur des mesures détecte un problème avec beaucoup moins de pièces.

## Un exemple simple

Vous voulez savoir si trois fournisseurs livrent un acier de même dureté.

1. Objectif : comparer une **position** (la dureté moyenne).
2. Nombre de groupes : **trois**.
3. Données normales ? Oui, d'après un test de normalité par fournisseur.
4. Recommandation : **ANOVA à un facteur**, puis une comparaison de Tukey pour savoir quels fournisseurs diffèrent.

## Erreurs fréquentes

- Faire plusieurs tests t deux à deux au lieu d'une ANOVA.
- Oublier qu'un plan apparié demande un test apparié.
- Tester la normalité sur toutes les données mélangées au lieu de la tester groupe par groupe.
- Choisir un test non paramétrique « par sécurité » avec beaucoup de données normales : on perd un peu de puissance sans raison.

## Pour résumer

- Le test dépend du **type de données**, du **nombre de groupes** et du **plan** (indépendant ou apparié).
- Les tests paramétriques (t, ANOVA) sont plus puissants quand leurs conditions sont remplies.
- Les tests non paramétriques sont plus robustes quand ces conditions ne sont pas remplies.

# Pour aller plus loin

## 1. Paramétrique ou non paramétrique

Un test **paramétrique** suppose une famille de lois (souvent normale) et teste un paramètre ($\mu$, $\sigma^2$). Un test **non paramétrique** fait des hypothèses plus faibles, souvent sur les **rangs** des observations.

- Efficacité relative asymptotique de Mann-Whitney par rapport au test t : $3/\pi \approx 0{,}955$ pour des données normales ; elle peut dépasser 1 (et même devenir infinie) pour des lois à queues épaisses. Elle ne descend jamais sous 0,864 (Hodges et Lehmann, 1956).
- Les tests de rangs ne testent pas exactement des médianes : Mann-Whitney teste $P(X > Y) = 1/2$. Il compare des médianes seulement si les deux lois ont la même forme (simple décalage).

## 2. Robustesse des tests classiques

- Le **test t** est robuste à la non-normalité pour des effectifs moyens (théorème central limite), surtout si les lois sont symétriques et les effectifs équilibrés.
- Le **test F de comparaison de variances** et le test de **Bartlett** sont, au contraire, **très sensibles** à la non-normalité. On leur préfère **Levene** ou **Brown-Forsythe** (Levene sur les écarts à la médiane).
- L'**ANOVA** est robuste à la non-normalité, mais sensible à l'inégalité des variances avec des effectifs déséquilibrés ; on utilise alors l'ANOVA de Welch.

## 3. Puissance selon le type de données

Pour détecter un décalage de la moyenne d'une variable normale, la dichotomisation (conforme / non conforme) détruit de l'information. Pour un seuil placé à la moyenne, l'efficacité relative du test sur la proportion par rapport au test sur la moyenne vaut $2/\pi \approx 0{,}64$ ; elle chute fortement quand le seuil est loin dans la queue, ce qui est le cas des tolérances d'un procédé capable. En pratique, il faut souvent 10 à 100 fois plus de pièces pour conclure avec des attributs.

## 4. Tests pour plusieurs proportions et tableaux de contingence

Le test du $\chi^2$ d'indépendance compare les effectifs observés $O_{ij}$ aux effectifs attendus $E_{ij} = \frac{(\text{total ligne } i)(\text{total colonne } j)}{N}$ :

$$\chi^2 = \sum_{i,j}\frac{(O_{ij}-E_{ij})^2}{E_{ij}}, \qquad \nu = (r-1)(c-1).$$

Condition usuelle : $E_{ij} \ge 5$ ; sinon, test exact de Fisher.

## 5. Démarche complète

Un test n'est qu'une étape. Une bonne analyse comprend : un graphique (boîtes à moustaches, histogramme, nuage de points) ; la vérification des conditions ; le test ; l'**intervalle de confiance de l'effet** ; l'interprétation dans le langage du métier.

## Références

- D. J. Sheskin, *Handbook of Parametric and Nonparametric Statistical Procedures*, Chapman & Hall.
- J. L. Hodges, E. L. Lehmann, « The efficiency of some nonparametric competitors of the t-test », *Annals of Mathematical Statistics*, 27 (1956).
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, chapitre 7 « Product and Process Comparisons ».
