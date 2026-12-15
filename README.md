# Six Sigma · Outils statistiques — ISAE-Supméca

Plateforme pédagogique en Python / [Streamlit](https://streamlit.io) : calculateurs statistiques et outils Six Sigma
organisés selon la démarche **DMAIC**, sans logiciel à installer.

## Contenu

| Section | Pages |
|---|---|
| Fondamentaux · Statistiques | Calculateur de distribution, générateur de distribution, échantillonnage de la moyenne et de la proportion, hypothèses et p-value, choisir un test |
| Fondamentaux · SPC | Introduction à la SPC (section prévue pour être enrichie) |
| D · Définir | Charte de projet, diagramme de Pareto |
| M · Mesurer | Statistiques descriptives, capabilité, niveaux sigma (Z ↔ PPM), Gage R&R croisé |
| A · Analyser | IC et tests pour 1 moyenne, 1 proportion, 2 moyennes, 2 proportions, 2 variances ; taille d'échantillon ; normalité ; ANOVA ; corrélation et régression |
| I · Innover / Améliorer | AMDE |
| Plans d'expériences (DOE) | Introduction ; plan factoriel complet 2ᵏ en 3 étapes (construire, analyser, graphiques et optimisation) ; plan factoriel fractionnaire 2ᵏ⁻ᵖ (générateurs, alias, résolution, analyse des contrastes) ; tables de Taguchi L4, L8, L9, L16 (effets moyens, S/N, ANOVA) ; surfaces de réponse (composite centré, Box-Behnken, isoréponses, point stationnaire, optimisation) ; exemple guidé du laminage |
| C · Contrôler | Cartes de contrôle I-MR, X̄-R, X̄-S, p, np, u, c avec règles de détection |
| Ressources | Les 40 jeux de données du cours |

Chaque calculateur accepte un jeu de données du cours, un fichier CSV/Excel importé ou des valeurs collées.

## Ajouter une page

Les pages sont découvertes automatiquement :

```
pages/
  15_fondamentaux_spc/
    _section.txt          ← nom de la section dans le menu
    01_introduction_spc.py
    _modele_page.py       ← modèle (ignoré car il commence par « _ »)
```

1. Copier `pages/15_fondamentaux_spc/_modele_page.py` sous un nouveau nom, par exemple `02_regles_de_nelson.py`.
2. Modifier la ligne `# titre:` (nom dans le menu) et, si besoin, `# icone:`.
3. Écrire le contenu, puis envoyer le fichier sur GitHub : le site se met à jour automatiquement.

Pour créer une **nouvelle section**, créer un dossier `pages/NN_nom/` contenant un fichier `_section.txt`.

## Jeux de données

`data/<nom du classeur>/NN - <nom de la feuille>.csv` : chaque classeur Excel d'origine est un dossier,
chaque feuille un fichier CSV. Pour ajouter un jeu : créer un dossier et y déposer un ou plusieurs CSV
(première ligne = noms des colonnes).

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Déploiement

Hébergé gratuitement sur [Streamlit Community Cloud](https://share.streamlit.io) à partir de ce dépôt
(branche `main`, fichier principal `app.py`). Chaque modification poussée sur `main` est publiée automatiquement.

## Organisation du code

- `app.py` — navigation (découverte automatique des pages)
- `lib/ui.py` — thème, en-têtes, encadrés ; couleurs ISAE-Supméca (#474C5A, #FF6E39)
- `lib/data.py` — chargement des données (cours, import, saisie)
- `lib/inference.py` — calculs d'intervalles de confiance et de tests (sans interface)
- `lib/calc.py` — écrans des calculateurs IC / tests
- `lib/distributions.py`, `lib/spc.py`, `lib/plots.py` — lois, cartes de contrôle, graphiques
- `lib/doe.py`, `lib/doe_ui.py` — plans d'expériences : construction, ajustement (effets, ANOVA, Lenth, courbure), graphiques
- `lib/doe_plus.py`, `lib/doe_plus_ui.py` — plans fractionnaires, tables de Taguchi, surfaces de réponse

Usage pédagogique : vérifier les conditions d'application des méthodes avant toute décision sur un procédé réel.

## Licence

© 2026 Marc Zolghadri · ISAE-Supméca. Voir le fichier [LICENSE](LICENSE).

- **Code source** (Python, mise en page, organisation du site) : tous droits réservés. Aucune réutilisation sans autorisation écrite.
- **Contenus pédagogiques** créés par l'auteur (textes explicatifs, exemples, tous les jeux de données : ISAE-Supmeca-MZ, CENTAURE, EX et MSPR) : [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.fr).
- **Éléments de tiers** (logo ISAE-Supméca, exemples cités d'ouvrages publiés, bibliothèques logicielles) : soumis aux droits de leurs titulaires.

