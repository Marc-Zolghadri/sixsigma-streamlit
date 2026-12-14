# Concepts de base

## À quoi sert cet outil ?

Cet outil compare une proportion observée à une **valeur cible** p₀. Exemples :

- Le fournisseur garantit au plus 2 % de pièces défectueuses. Sur 300 pièces, 11 sont défectueuses (3,7 %). La garantie est-elle respectée ?
- Le taux de livraisons à l'heure doit être d'au moins 95 %. Sur 200 livraisons, 182 sont à l'heure (91 %). Est-on sous l'objectif ?

## Les mots à connaître

| Mot | Signification |
|---|---|
| **p₀** | Proportion de référence (garantie, objectif, historique). |
| **H₀** | La vraie proportion est égale à p₀. |
| **Hₐ** | Elle est différente (≠), plus grande (>) ou plus petite (<). |
| **Test exact** | Test fondé directement sur la loi binomiale, valable pour tous les effectifs. |

## Un exemple simple

Garantie : p₀ = 2 %. Observé : 11 défectueuses sur 300.

1. H₀ : p = 0,02. Hₐ : p > 0,02 (on soupçonne un taux trop élevé).
2. Si H₀ est vraie, on attend 300 × 0,02 = 6 défectueuses.
3. Test exact : la probabilité d'en observer 11 ou plus, avec p = 2 %, vaut environ 0,04.
4. 0,04 < 0,05 : on rejette H₀. Le taux du fournisseur dépasse probablement 2 %.

## Quelle méthode choisir ?

- **Exacte (binomiale)** : toujours valable. À préférer quand les effectifs sont petits ou les proportions faibles.
- **Approximation normale (z)** : valable si n × p₀ ≥ 10 et n × (1 − p₀) ≥ 10. La page vous prévient sinon.

Dans l'exemple, n × p₀ = 6 : l'approximation normale serait peu fiable.

## Comment utiliser la page

1. Saisissez le nombre de succès et n (ou choisissez une colonne et la modalité « succès »).
2. Saisissez p₀ et choisissez Hₐ et α.
3. Choisissez la méthode.
4. Lisez la décision, la p-value et le graphique de la loi binomiale sous H₀ (la zone orange correspond à la p-value).

## Erreurs fréquentes

- Utiliser l'approximation normale avec très peu de défauts attendus.
- Conclure « garantie respectée » parce que p > 0,05 : l'échantillon est peut-être trop petit pour détecter un écart.

## Pour résumer

- Le test compare le nombre de succès observé à celui attendu sous H₀.
- Le test exact est le plus sûr.
- Pour des proportions faibles, il faut de grands échantillons.

# Pour aller plus loin

## 1. Test exact binomial

Sous $H_0$, le nombre de succès $X$ suit $\mathcal B(n, p_0)$. Pour $H_a : p > p_0$ et $x$ observé :

$$p\text{-value} = P(X \ge x) = \sum_{k=x}^{n}\binom nk p_0^k(1-p_0)^{n-k}.$$

Pour $H_a : p \ne p_0$, plusieurs définitions existent ; une méthode courante additionne les probabilités de toutes les issues **au plus aussi probables** que l'issue observée. À cause du caractère discret de la loi, le risque réel est en général **inférieur** à α (test conservateur).

## 2. Test z

$$z = \frac{\hat p - p_0}{\sqrt{p_0(1-p_0)/n}} \approx \mathcal N(0,1) \text{ sous } H_0.$$

On utilise $p_0$ (et non $\hat p$) dans l'erreur type, car la variance est calculée sous $H_0$ : c'est le **test score**, cohérent avec l'intervalle de Wilson.

## 3. Puissance et taille d'échantillon

Pour détecter une vraie proportion $p_1$ face à $p_0$ (unilatéral) :

$$n \approx \left(\frac{z_{1-\alpha}\sqrt{p_0(1-p_0)} + z_{1-\beta}\sqrt{p_1(1-p_1)}}{p_1-p_0}\right)^2.$$

Exemple : distinguer 2 % de 4 % avec α = 5 % et une puissance de 80 % demande environ 390 pièces.

## 4. Lien avec l'échantillonnage pour acceptation

Les plans d'échantillonnage (ISO 2859-1) reposent sur ce test : on accepte un lot si le nombre de défectueux dans $n$ pièces est au plus $c$. La **courbe d'efficacité** $P_a(p) = P(X \le c \mid p)$ donne la probabilité d'accepter selon le taux réel ; elle fixe le risque fournisseur (au niveau de qualité acceptable) et le risque client (au niveau de qualité limite).

## Références

- A. Agresti, *Categorical Data Analysis*, Wiley.
- ISO 2859-1 : *Règles d'échantillonnage pour les contrôles par attributs*.
- D. C. Montgomery, *Introduction to Statistical Quality Control*, chapitre 15 (échantillonnage pour acceptation).
