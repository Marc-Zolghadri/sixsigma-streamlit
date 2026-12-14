# Concepts de base

## À quoi sert cet outil ?

Toutes les grandeurs ne suivent pas une loi normale. Un temps de réparation, une rugosité, un faux-rond ou une concentration sont souvent **asymétriques** : beaucoup de petites valeurs et quelques grandes.

Cet outil essaie **13 lois de probabilité** sur vos données, les **classe** de la mieux adaptée à la moins adaptée, puis calcule une **capabilité adaptée** à la loi choisie.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Ajuster une loi** | Trouver les paramètres de la loi qui collent le mieux aux données. |
| **Vraisemblance** | Mesure de la compatibilité entre la loi ajustée et les données. Plus elle est grande, mieux c'est. |
| **AICc** | Critère de classement : il récompense la qualité d'ajustement et pénalise le nombre de paramètres. **Plus il est petit, mieux c'est.** |
| **ΔAICc** | Écart d'AICc avec la meilleure loi. Moins de 2 : les deux lois sont presque équivalentes. |
| **Poids d'Akaike** | Probabilité relative que chaque loi soit la meilleure du lot. |
| **Quantile** | Valeur sous laquelle se trouve une proportion donnée des données. |
| **Méthode des percentiles** | Capabilité calculée avec les quantiles de la loi ajustée, au lieu de μ ± 3σ. |

## Les lois proposées

| Loi | Forme typique |
|---|---|
| Normale | Symétrique en cloche. |
| Cauchy, t de Student | Symétriques, avec des queues plus épaisses (valeurs extrêmes fréquentes). |
| Exponentielle | Décroissante depuis 0 (temps entre pannes). |
| Gamma, Weibull, log-normale | Positives et asymétriques (durées, rugosités, temps de réparation). |
| Ex-gaussienne | Normale + une queue exponentielle à droite (temps de réaction, temps de cycle). |
| SHASH | Très souple : règle séparément l'asymétrie et l'épaisseur des queues. |
| SHASH avec masse en 0 | Comme SHASH, avec une proportion de valeurs exactement nulles. |
| Johnson (SU, SB, SL) | Famille qui couvre presque toutes les formes. |
| Mélange de 2 ou 3 normales | Données qui viennent de plusieurs populations (machines, fournisseurs). |

## Un exemple simple

80 temps de réparation ; engagement de service : 8 h maximum.

1. La normalité est rejetée : longue queue à droite.
2. Classement : Weibull (meilleur AICc), puis Gamma. Les deux sont presque équivalentes.
3. Paramètres de la Weibull : forme 1,44, échelle 2,85 h.
4. Pourcentage prévu au-delà de 8 h : 1,2 %. Ppu (percentiles) = 0,70.
5. Avec la loi normale, on aurait prévu 0,15 % et Ppk = 0,99 : un risque **8 fois sous-estimé**.

## Comment utiliser la page

1. Choisissez les données et la colonne.
2. Choisissez les lois à essayer (toutes par défaut).
3. Lisez le **classement** : AICc, ΔAICc, poids, BIC, et les tests KS et A² d'adéquation.
4. Regardez les **courbes superposées** à l'histogramme.
5. Choisissez une loi : la page affiche ses **paramètres** (avec erreur type et intervalle de confiance), ses quantiles, et les graphiques densité, Q-Q et fonction de répartition.
6. Saisissez la LSI et / ou la LSS : la page donne le pourcentage prévu hors limites, les PPM et les indices Pp, Ppk par percentiles.

## Comment choisir la loi

- Prenez la loi avec le plus petit AICc, **sauf** si une loi presque aussi bonne (ΔAICc < 2) est plus simple ou a un sens physique (Weibull pour des durées de vie, log-normale pour des produits d'effets).
- Vérifiez le graphique **Q-Q** : les points doivent suivre la droite, surtout dans la queue qui vous intéresse (côté de la limite).
- Un **mélange** classé en tête est un signal : vos données mélangent peut-être plusieurs populations. Cherchez la cause (machine, fournisseur, équipe) et analysez les groupes séparément.

## Erreurs fréquentes

- Choisir la loi qui donne le meilleur indice, et non la mieux ajustée.
- Faire confiance à un ajustement avec moins de 50 valeurs pour prédire des PPM très faibles.
- Ajuster une loi sur un procédé instable : la loi ne représente alors aucune période réelle.

## Pour résumer

- Les données asymétriques demandent une loi adaptée.
- Le classement se fait par l'AICc (plus petit = meilleur).
- La capabilité se calcule ensuite par la méthode des percentiles.

# Pour aller plus loin

## 1. Estimation par maximum de vraisemblance

Pour une loi de densité $f(x;\theta)$, on maximise la log-vraisemblance

$$\ell(\theta) = \sum_{i=1}^n \ln f(x_i;\theta).$$

Sous des conditions de régularité, l'estimateur $\hat\theta$ est asymptotiquement normal, de matrice de covariance l'inverse de l'information de Fisher. La page estime celle-ci par la **hessienne numérique** de $-\ell$ en $\hat\theta$ : $\widehat{\operatorname{Var}}(\hat\theta) = \left[-\nabla^2\ell(\hat\theta)\right]^{-1}$. Les erreurs types et les intervalles $\hat\theta_j \pm 1{,}96\,\widehat{se}_j$ en découlent.

## 2. Critères d'information

Avec $k$ paramètres :

$$AIC = -2\ell(\hat\theta) + 2k, \qquad AICc = AIC + \frac{2k(k+1)}{n-k-1}, \qquad BIC = -2\ell(\hat\theta) + k\ln n.$$

L'AIC estime la distance de Kullback-Leibler entre la loi ajustée et la vraie loi (Akaike, 1974) ; l'AICc corrige son biais pour de petits échantillons (Hurvich et Tsai, 1989). Les **poids d'Akaike** $w_j = \frac{e^{-\Delta_j/2}}{\sum_m e^{-\Delta_m/2}}$ s'interprètent comme la probabilité relative de chaque modèle dans l'ensemble considéré. Le BIC pénalise davantage la complexité et tend à choisir des modèles plus simples quand $n$ est grand.

## 3. Lois particulières

- **SHASH** (sinh-arcsinh, Jones et Pewsey, 2009) : si $Z \sim \mathcal N(0,1)$, $X = \xi + \sigma\,\sinh\!\left(\frac{\sinh^{-1}(Z)+\varepsilon}{\delta}\right)$ ; $\varepsilon$ règle l'asymétrie, $\delta$ l'épaisseur des queues ($\delta = 1$, $\varepsilon = 0$ : loi normale).
- **Johnson** (1949) : $Z = \gamma + \delta\,g\!\left(\frac{X-\xi}{\lambda}\right)$ avec $g = \ln$ (SL, log-normale à 3 paramètres), $g(y) = \ln\frac{y}{1-y}$ (SB, bornée) ou $g = \sinh^{-1}$ (SU, non bornée). Le système couvre tout le plan (asymétrie, aplatissement) atteignable.
- **Mélange de normales** : $f(x) = \sum_{j=1}^K \pi_j\,\varphi(x;\mu_j,\sigma_j)$, estimé par l'algorithme **EM** (Dempster, Laird, Rubin, 1977), avec plusieurs points de départ et un plancher sur les $\sigma_j$ pour éviter les solutions dégénérées (vraisemblance infinie quand une composante se resserre sur une seule valeur).
- **Masse en 0** : $f(x) = \pi\,\mathbb 1_{x=0} + (1-\pi)\,f_{SHASH}(x)$, avec $\hat\pi = n_0/n$.

## 4. Tests d'adéquation affichés

- **Kolmogorov-Smirnov** : $D = \sup_x |F_n(x) - F(x;\hat\theta)|$.
- **Anderson-Darling** $A^2$ : pondère davantage les queues.

Quand les paramètres sont estimés sur les mêmes données, les valeurs critiques classiques ne s'appliquent plus (les tests deviennent conservateurs). La page les utilise comme **indicateurs** de classement, pas comme tests formels.

## 5. Capabilité par percentiles (ISO 22514-2)

$$P_p = \frac{LSS-LSI}{Q(0{,}99865)-Q(0{,}00135)}, \qquad P_{pu} = \frac{LSS-Q(0{,}5)}{Q(0{,}99865)-Q(0{,}5)}, \qquad P_{pl} = \frac{Q(0{,}5)-LSI}{Q(0{,}5)-Q(0{,}00135)},$$

et $P_{pk} = \min(P_{pl}, P_{pu})$. Pour une loi normale, on retrouve exactement les formules classiques. Les PPM prévus sont $10^6\,[F(LSI) + 1-F(LSS)]$.

**Prudence** : les quantiles extrêmes (0,135 % et 99,865 %) sont des **extrapolations** du modèle bien au-delà des données quand $n$ est modeste. Deux lois presque équivalentes au centre peuvent donner des PPM très différents dans la queue. Il faut alors privilégier la loi qui a un sens physique, et rester prudent sur les PPM.

## Références

- H. Akaike, « A new look at the statistical model identification », *IEEE Trans. Automatic Control*, 19 (1974).
- C. M. Hurvich, C.-L. Tsai, « Regression and time series model selection in small samples », *Biometrika*, 76 (1989).
- K. P. Burnham, D. R. Anderson, *Model Selection and Multimodel Inference*, Springer.
- M. C. Jones, A. Pewsey, « Sinh-arcsinh distributions », *Biometrika*, 96 (2009).
- N. L. Johnson, « Systems of frequency curves generated by methods of translation », *Biometrika*, 36 (1949).
- ISO 22514-2 : *Aptitude et performance des processus — Modèles de distribution dépendant du temps*.
