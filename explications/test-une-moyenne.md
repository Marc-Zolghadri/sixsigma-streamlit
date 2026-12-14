# Concepts de base

## À quoi sert cet outil ?

Cet outil compare la moyenne d'un échantillon à une **valeur cible** μ₀. Il répond à des questions comme :

- La moyenne du diamètre est-elle égale à la cote nominale 25,000 mm ?
- Le temps moyen de changement d'outil dépasse-t-il l'objectif de 5 min ?
- Le poids moyen des sachets est-il au moins de 500 g ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **μ₀** | Valeur cible ou de référence. |
| **H₀** | La vraie moyenne est égale à μ₀. |
| **Hₐ** | La vraie moyenne est différente de μ₀ (≠), plus grande (>) ou plus petite (<). |
| **Statistique t** | Écart entre x̄ et μ₀, divisé par l'erreur type s / √n. |
| **p-value** | Probabilité d'un écart au moins aussi grand, si H₀ est vraie. |

## Un exemple simple

Le poids nominal d'un sachet est 500 g. On pèse 25 sachets : moyenne 499,4 g, écart-type 1,2 g. Les sachets sont-ils trop légers ?

1. H₀ : μ = 500. Hₐ : μ < 500 (on cherche à montrer un sous-remplissage).
2. Erreur type : 1,2 / √25 = 0,24 g.
3. t = (499,4 − 500) / 0,24 = −2,5.
4. p-value (unilatérale, 24 degrés de liberté) ≈ 0,01.
5. 0,01 < 0,05 : on rejette H₀. Les sachets sont en moyenne trop légers, d'environ 0,6 g.

## Comment choisir Hₐ

- Utilisez **≠** si un écart dans un sens ou dans l'autre vous intéresse. C'est le choix par défaut.
- Utilisez **>** ou **<** seulement si la question est clairement dans un sens, **et** si vous le décidez **avant** de voir les données.

## Comment utiliser la page

1. Choisissez la saisie : données ou statistiques résumées.
2. Saisissez μ₀ et choisissez Hₐ.
3. Choisissez α.
4. Cochez « σ connu » seulement si l'écart-type de la population est réellement connu (rare).
5. Lisez la décision, la p-value, l'intervalle de confiance et le graphique.
6. Si les données ne sont pas normales et peu nombreuses, regardez aussi le test non paramétrique proposé (Wilcoxon).

## Erreurs fréquentes

- Conclure « la moyenne est égale à μ₀ » parce que p > 0,05. On peut seulement dire que l'écart n'est pas démontré.
- Oublier de regarder si l'écart est important en pratique.
- Tester des données non indépendantes (mesures répétées sur la même pièce comptées comme des pièces différentes).

## Pour résumer

- Le test compare x̄ à μ₀ en tenant compte de la dispersion et de n.
- La p-value dit si l'écart peut venir du hasard.
- L'intervalle de confiance dit de combien la moyenne s'écarte de μ₀.

# Pour aller plus loin

## 1. Test de Student à un échantillon

Sous $H_0 : \mu = \mu_0$ et pour des données i.i.d. normales :

$$t = \frac{\bar x - \mu_0}{s/\sqrt n} \sim t_{n-1}.$$

| $H_a$ | p-value |
|---|---|
| $\mu \ne \mu_0$ | $2\,P(T_{n-1} \ge \lvert t\rvert)$ |
| $\mu > \mu_0$ | $P(T_{n-1} \ge t)$ |
| $\mu < \mu_0$ | $P(T_{n-1} \le t)$ |

Si $\sigma$ est connu, on utilise $z = (\bar x-\mu_0)/(\sigma/\sqrt n)$ et la loi normale.

## 2. Lien avec l'intervalle de confiance

On rejette $H_0$ au niveau α (bilatéral) si et seulement si $\mu_0$ est hors de l'IC à $1-\alpha$. Pour un test unilatéral, on compare $\mu_0$ à la borne unilatérale correspondante.

## 3. Puissance

Sous $H_a$, avec un écart réel $\delta = \mu-\mu_0$, la statistique suit une loi de Student **non centrale** de paramètre $\lambda = \delta\sqrt n/\sigma$. La puissance vaut $P(|T'_{n-1,\lambda}| > t_{1-\alpha/2;\,n-1})$. Approximation normale : $n \approx \left(\frac{(z_{1-\alpha/2}+z_{1-\beta})\sigma}{\delta}\right)^2$.

## 4. Alternative non paramétrique : Wilcoxon signé

On classe les écarts $|x_i - \mu_0|$ par rangs, puis on additionne les rangs des écarts positifs : $W^+$. Sous $H_0$ (loi symétrique autour de $\mu_0$), $E[W^+] = n(n+1)/4$ et $\operatorname{Var}(W^+) = n(n+1)(2n+1)/24$. Ce test suppose la **symétrie** ; sans elle, on utilise le test du signe (binomial), moins puissant.

## 5. Données dépendantes

Si les observations sont autocorrélées (mesures successives d'un procédé), l'erreur type $s/\sqrt n$ sous-estime la vraie incertitude ; le test devient trop optimiste (trop de rejets). Il faut alors espacer les prélèvements, moyenner par lots, ou modéliser la dépendance.

## Références

- W. S. Gosset (« Student »), « The probable error of a mean », *Biometrika*, 6 (1908).
- F. Wilcoxon, « Individual comparisons by ranking methods », *Biometrics Bulletin*, 1 (1945).
- D. C. Montgomery, G. C. Runger, *Applied Statistics and Probability for Engineers*, chapitre 9.
