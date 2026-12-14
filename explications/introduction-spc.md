# Concepts de base

## À quoi sert cette page ?

Cette page présente la **maîtrise statistique des procédés**, souvent appelée **SPC** (*Statistical Process Control*). La SPC sert à piloter un procédé avec des données, au lieu de réagir à chaque mesure.

Elle repose sur une idée simple : **tout procédé varie**. Il faut savoir si cette variation est normale ou si elle signale un problème.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Variabilité** | Différence entre des pièces fabriquées de la même façon. Elle existe toujours. |
| **Cause commune** | Petite cause, toujours présente, qui crée la variation naturelle du procédé. |
| **Cause spéciale** | Événement précis et inhabituel qui modifie le procédé (outil cassé, nouveau lot). |
| **Procédé sous contrôle** | Procédé qui n'a que des causes communes. Il est stable et prévisible. |
| **Carte de contrôle** | Graphique qui suit une mesure dans le temps, avec une ligne centrale et deux limites. |

## Une image pour comprendre

Pensez au temps de votre trajet domicile – travail.

- Il varie chaque jour de quelques minutes : feux, circulation, météo. Ce sont des **causes communes**. Vous ne changez pas d'itinéraire pour 3 minutes de plus.
- Un jour, il dure une heure de plus : un accident a fermé la route. C'est une **cause spéciale**. Elle a une explication précise.

Pour réduire les causes communes, il faut changer le système (un autre itinéraire, un autre horaire). Pour une cause spéciale, il faut trouver l'événement et l'éviter.

## Les deux erreurs à éviter

1. **Réagir à une cause commune** comme à une cause spéciale. Exemple : régler la machine après chaque pièce un peu haute. Ce sur-réglage **augmente** la variation.
2. **Ignorer une cause spéciale**. Exemple : laisser tourner une machine dont l'outil s'use, jusqu'aux rebuts.

La carte de contrôle aide à éviter ces deux erreurs.

## Comment fonctionne une carte de contrôle

- On place les mesures **dans l'ordre du temps**.
- La **ligne centrale** est la moyenne.
- Les **limites de contrôle** sont à environ 3 écarts-types de part et d'autre. Elles viennent du procédé, **pas** de la tolérance du client.
- Un point hors des limites, ou un motif anormal, signale une cause spéciale probable.

## SPC et capabilité

| Question | Outil |
|---|---|
| Le procédé est-il **stable** ? | Carte de contrôle |
| Le procédé satisfait-il le **client** ? | Capabilité (Cp, Cpk) |

Il faut d'abord la stabilité, puis la capabilité. Un procédé stable peut être non capable (trop dispersé). Un procédé capable aujourd'hui mais instable peut ne plus l'être demain.

## Comment utiliser la page

- Lisez les deux colonnes : types de variation, principe de la carte, règles de détection, choix de la carte.
- Regardez l'illustration : un procédé stable, puis un procédé avec une cause spéciale.
- Suivez le lien vers la page **Cartes de contrôle** pour construire une carte avec vos données.

## Pour résumer

- Toute variation n'est pas un problème.
- La SPC distingue le bruit (causes communes) du signal (causes spéciales).
- On cherche une cause spéciale quand la carte donne un signal, et seulement dans ce cas.

# Pour aller plus loin

## 1. Origine

Walter A. Shewhart, aux laboratoires Bell, propose la carte de contrôle en 1924 et formalise la théorie dans *Economic Control of Quality of Manufactured Product* (1931). W. Edwards Deming diffuse la démarche, notamment au Japon après 1950. Il appelle les causes spéciales des « causes assignables » et insiste sur le rôle du management : la plupart des causes communes relèvent du système, donc de la direction.

## 2. Définition statistique de la stabilité

Un procédé est **sous contrôle statistique** si ses observations peuvent être modélisées comme tirées d'une même loi, de façon indépendante dans le temps :

$$X_t = \mu + \varepsilon_t, \qquad \varepsilon_t \ \text{i.i.d.}, \ E[\varepsilon_t] = 0,\ \operatorname{Var}(\varepsilon_t) = \sigma^2.$$

Une cause spéciale se traduit par un changement de $\mu$ (décalage, dérive), de $\sigma$, ou par l'apparition d'une dépendance entre observations.

## 3. Pourquoi trois sigmas ?

Shewhart choisit les limites à $\pm 3\sigma$ pour un compromis **économique** entre deux coûts : chercher une cause qui n'existe pas (fausse alarme) et laisser passer une cause réelle. Pour une statistique normale, la probabilité de fausse alarme vaut 0,27 % par point, soit une fausse alarme tous les 370 points en moyenne. L'inégalité de **Tchebychev** garantit, quelle que soit la loi, au moins $1 - 1/9 \approx 89$ % des points dans $\pm 3\sigma$ ; pour les lois unimodales, l'inégalité de **Vysochanskij-Petunin** porte ce minimum à 95 %.

## 4. Expérience de l'entonnoir (Deming)

On lâche une bille à travers un entonnoir au-dessus d'une cible. La règle « déplacer l'entonnoir pour compenser chaque écart » double la variance de la position : si $X_t = \varepsilon_t - \varepsilon_{t-1}$, alors $\operatorname{Var}(X_t) = 2\sigma^2$. C'est la démonstration formelle du sur-réglage.

## 5. Phases d'utilisation

- **Phase 1** : analyse rétrospective, recherche des causes spéciales, établissement de limites de référence.
- **Phase 2** : surveillance en temps réel avec des limites figées.

## 6. Au-delà de Shewhart

- **CUSUM** (Page, 1954) et **EWMA** (Roberts, 1959) : détection plus rapide des petits décalages persistants.
- Cartes **multivariées** (T² de Hotelling) pour plusieurs caractéristiques corrélées.
- Cartes pour données **autocorrélées** : modélisation ARIMA et surveillance des résidus.

## Références

- W. A. Shewhart, *Economic Control of Quality of Manufactured Product*, Van Nostrand, 1931.
- W. E. Deming, *Out of the Crisis*, MIT Press, 1986.
- D. J. Wheeler, *Understanding Variation: The Key to Managing Chaos*, SPC Press.
- D. C. Montgomery, *Introduction to Statistical Quality Control*, Wiley.
