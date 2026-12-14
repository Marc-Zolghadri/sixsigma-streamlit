# Concepts de base

## À quoi sert cet outil ?

Cet outil montre comment varie une **proportion** calculée sur un échantillon. Exemple : le pourcentage de pièces défectueuses dans un lot de 50 pièces.

Même si le procédé produit exactement 10 % de défectueux, un échantillon de 50 pièces n'en contient pas toujours 5. Il peut en contenir 2, 5 ou 9. La page tire de nombreux échantillons et montre cette variation.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Proportion p** | Part réelle des pièces défectueuses dans toute la production. |
| **Proportion observée p̂** | Nombre de défectueux dans l'échantillon, divisé par n. |
| **Loi binomiale** | Loi du nombre de défectueux dans n pièces, quand chaque pièce est défectueuse avec la probabilité p. |
| **Erreur type** | Écart-type de p̂ : environ √(p(1−p)/n). |

## Les résultats à retenir

1. p̂ est centrée sur p : en moyenne, elle ne se trompe pas.
2. Son écart-type vaut √(p(1−p) / n). Il diminue quand n augmente.
3. Quand **np ≥ 10** et **n(1−p) ≥ 10**, la loi de p̂ ressemble à une loi normale. La page vérifie cette condition et l'affiche.

## Un exemple simple

Le procédé produit p = 10 % de défectueux. On contrôle des échantillons de n = 50 pièces.

- Écart-type de p̂ : √(0,10 × 0,90 / 50) ≈ 0,042, soit **4,2 points**.
- Environ 95 % des échantillons donnent une proportion entre 10 − 2 × 4,2 ≈ 2 % et 10 + 8 ≈ 18 %.
- Conclusion : avec 50 pièces, observer 16 % de défectueux n'est **pas** une preuve que le procédé s'est dégradé.
- Ici np = 5 : la condition np ≥ 10 n'est pas remplie. La loi de p̂ est encore asymétrique et en escalier.

Avec n = 500 : écart-type ≈ 1,3 point, et la loi devient presque normale.

## Comment utiliser la page

1. Choisissez la proportion p de la population.
2. Choisissez la taille n de chaque échantillon et le nombre d'échantillons.
3. Lisez le message sur la condition np ≥ 10 et n(1−p) ≥ 10.
4. Comparez l'histogramme des proportions et la courbe normale.

## Erreurs fréquentes

- Conclure à une dégradation sur un petit échantillon.
- Utiliser l'approximation normale quand p est très petit (1 %, 0,1 %) avec un n modeste.
- Oublier que les données de type oui / non contiennent **beaucoup moins d'information** que des mesures. Il faut des échantillons bien plus grands.

## Pour résumer

- Une proportion d'échantillon fluctue autour de la vraie proportion.
- Sa précision dépend de n et de p.
- L'approximation normale demande np ≥ 10 et n(1−p) ≥ 10.

# Pour aller plus loin

## 1. Loi exacte

Le nombre de défectueux $X$ dans un échantillon de taille $n$ suit une loi binomiale $\mathcal B(n,p)$ (tirage avec remise, ou population très grande devant $n$) :

$$P(X = k) = \binom nk p^k (1-p)^{n-k}, \qquad E[\hat p] = p, \qquad \operatorname{Var}(\hat p) = \frac{p(1-p)}{n}.$$

Sans remise dans un lot de taille $N$, la loi est **hypergéométrique** et la variance est multipliée par le facteur de correction $\frac{N-n}{N-1}$.

## 2. Approximation normale

Par le théorème de Moivre-Laplace, $\frac{\hat p - p}{\sqrt{p(1-p)/n}} \to \mathcal N(0,1)$. La condition $np \ge 10$ et $n(1-p)\ge 10$ (certains auteurs acceptent 5) garantit une asymétrie modérée : l'asymétrie de la binomiale vaut $\frac{1-2p}{\sqrt{np(1-p)}}$.

La **correction de continuité** améliore l'approximation : $P(X \le k) \approx \Phi\!\left(\frac{k + 0{,}5 - np}{\sqrt{np(1-p)}}\right)$.

## 3. Conséquences pour les intervalles de confiance

L'intervalle de **Wald** $\hat p \pm z\sqrt{\hat p(1-\hat p)/n}$ a un taux de couverture réel souvent inférieur au taux annoncé quand $p$ est proche de 0 ou de 1 (Brown, Cai et DasGupta, 2001). On préfère :

- l'intervalle de **Wilson** (score), qui inverse le test score ;
- l'intervalle **exact de Clopper-Pearson**, fondé sur la loi binomiale (conservateur) ;
- l'intervalle **d'Agresti-Coull** (ajout de $z^2/2$ succès et $z^2/2$ échecs).

## 4. Taille d'échantillon

Pour estimer $p$ à $\pm E$ près au niveau $1-\alpha$ : $n = \frac{z_{1-\alpha/2}^2\,p(1-p)}{E^2}$. Le maximum est atteint pour $p = 0{,}5$ : $n = 1\,068$ pour $E = 3$ points à 95 %. Pour détecter des proportions très faibles (quelques PPM), les attributs sont inefficaces : on préfère mesurer une variable continue et calculer une capabilité.

## 5. Lien avec la carte p

Les limites de la carte p, $\bar p \pm 3\sqrt{\bar p(1-\bar p)/n_i}$, découlent directement de la variance binomiale. Si la variation réelle d'un échantillon à l'autre dépasse cette variance (surdispersion), les limites sont trop étroites : voir la carte p' de Laney.

## Références

- L. D. Brown, T. T. Cai, A. DasGupta, « Interval Estimation for a Binomial Proportion », *Statistical Science*, 16 (2001).
- A. Agresti, *Categorical Data Analysis*, Wiley.
- D. C. Montgomery, *Introduction to Statistical Quality Control*, chapitre 7.
