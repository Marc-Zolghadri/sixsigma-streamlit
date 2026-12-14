# Concepts de base

## À quoi sert cet outil ?

Cet outil estime une **proportion** avec une plage de valeurs plausibles. Exemples :

- Sur 400 pièces contrôlées, 14 sont défectueuses. Quel est le vrai taux de défectueux de la production ?
- Sur 120 clients interrogés, 90 sont satisfaits. Quelle est la vraie proportion de clients satisfaits ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Succès** | La modalité que l'on compte (par exemple « défectueux »). Le mot ne veut pas dire « bon ». |
| **p̂** | Proportion observée : nombre de succès / n. |
| **p** | Vraie proportion dans la population (inconnue). |
| **Intervalle de confiance** | Plage de valeurs plausibles pour p. |

## Un exemple simple

14 pièces défectueuses sur 400 : p̂ = 3,5 %.

- Intervalle de Wilson à 95 % : environ **[2,1 % ; 5,8 %]**.
- Le vrai taux est donc probablement entre 2 et 6 %.
- Avec seulement 40 pièces et 1 défectueuse (2,5 %), l'intervalle irait d'environ 0,4 % à 13 % : on ne sait presque rien.

## Quelle méthode choisir ?

| Méthode | Quand l'utiliser |
|---|---|
| **Wilson (recommandée)** | Dans presque tous les cas. Bonne précision, même avec peu de succès. |
| **Exacte (Clopper-Pearson)** | Quand on veut être sûr de ne pas sous-estimer l'incertitude. Elle est un peu plus large. |
| **Wald** | Méthode des livres d'introduction. Peu fiable si n × p̂ ou n × (1 − p̂) est inférieur à 10. La page vous prévient dans ce cas. |

## Comment utiliser la page

1. Choisissez la saisie : **statistiques résumées** (nombre de succès et n) ou **données** (une colonne de catégories ; choisissez la modalité comptée comme « succès »).
2. Choisissez la méthode, le niveau de confiance et le type d'intervalle.
3. Lisez l'intervalle.

## Erreurs fréquentes

- Utiliser l'intervalle de Wald avec très peu de défauts : il peut même donner une borne inférieure négative.
- Conclure « 0 défaut observé, donc 0 % de défauts ». Avec 0 défaut sur n pièces, la borne supérieure à 95 % vaut environ 3 / n.

## Pour résumer

- Une proportion estimée est très imprécise avec peu de données.
- Préférez Wilson ou la méthode exacte.
- Zéro défaut observé ne veut pas dire zéro défaut.

# Pour aller plus loin

## 1. Intervalle de Wald

$$\hat p \pm z_{1-\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}.$$

Il découle de l'approximation normale de $\hat p$ avec une variance estimée en $\hat p$. Son taux de couverture réel oscille fortement et reste souvent bien en dessous de $1-\alpha$, même pour des $n$ assez grands (Brown, Cai, DasGupta, 2001).

## 2. Intervalle de Wilson (score)

On inverse le test score $\frac{|\hat p - p|}{\sqrt{p(1-p)/n}} \le z$ : les bornes sont les racines d'une équation du second degré en $p$ :

$$\frac{\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}}{1+\frac{z^2}{n}}.$$

Le centre est tiré vers 1/2, ce qui corrige le biais de Wald près de 0 et de 1.

## 3. Intervalle exact de Clopper-Pearson

Avec $x$ succès sur $n$, les bornes sont les valeurs de $p$ pour lesquelles les tests binomiaux unilatéraux sont à la limite du rejet. Elles s'expriment par des quantiles de lois bêta :

$$p_{inf} = B\!\left(\tfrac\alpha2;\ x,\ n-x+1\right), \qquad p_{sup} = B\!\left(1-\tfrac\alpha2;\ x+1,\ n-x\right).$$

Sa couverture est toujours au moins égale à $1-\alpha$ : il est **conservateur**.

## 4. Cas zéro défaut et « règle de trois »

Avec $x = 0$, la borne supérieure exacte unilatérale à 95 % vérifie $(1-p)^n = 0{,}05$, d'où $p_{sup} = 1 - 0{,}05^{1/n} \approx 3/n$. Pour démontrer un taux inférieur à 0,1 % avec 95 % de confiance, il faut contrôler environ 3 000 pièces sans défaut.

## 5. Populations finies

Pour un lot de taille $N$ contrôlé sans remise, le nombre de défectueux suit une loi hypergéométrique ; la variance de $\hat p$ est multipliée par $(N-n)/(N-1)$. L'effet est négligeable si $n < N/10$.

## Références

- E. B. Wilson, « Probable inference, the law of succession, and statistical inference », *JASA*, 22 (1927).
- C. J. Clopper, E. S. Pearson, « The use of confidence or fiducial limits illustrated in the case of the binomial », *Biometrika*, 26 (1934).
- L. D. Brown, T. T. Cai, A. DasGupta, « Interval Estimation for a Binomial Proportion », *Statistical Science*, 16 (2001).
