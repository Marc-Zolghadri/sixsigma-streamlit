# titre: AMDE (FMEA)
# icone: :material/warning:
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.data import read_sheets
from lib.plots import layout
from lib.ui import header, box, method, ORANGE, GRIS, ARDOISE

header("AMDE — Analyse des modes de défaillance et de leurs effets",
       "Coter gravité, occurrence et détection pour chaque mode de défaillance, puis prioriser par l'IPR.")

DEFAULT = pd.DataFrame([
    {"Étape / fonction": "Laminage", "Mode de défaillance": "Épaisseur hors tolérance", "Effet": "Pièce rebutée",
     "Cause": "Température trop basse", "Contrôle actuel": "Mesure en fin de ligne", "G": 7, "O": 5, "D": 4,
     "Action recommandée": "Régulation de température"},
    {"Étape / fonction": "Laminage", "Mode de défaillance": "Rayures de surface", "Effet": "Retouche",
     "Cause": "Rouleaux usés", "Contrôle actuel": "Contrôle visuel", "G": 4, "O": 6, "D": 6,
     "Action recommandée": "Maintenance préventive des rouleaux"},
    {"Étape / fonction": "Expédition", "Mode de défaillance": "Mauvaise étiquette", "Effet": "Livraison erronée",
     "Cause": "Saisie manuelle", "Contrôle actuel": "Aucun", "G": 8, "O": 3, "D": 9,
     "Action recommandée": "Lecture code-barres"},
])

st.markdown("Saisissez ou modifiez les lignes (ajout avec la ligne vide en bas). **G**ravité, **O**ccurrence et "
            "**D**étection sont cotées de 1 à 10.")
ed = st.data_editor(DEFAULT, num_rows="dynamic", hide_index=True, width="stretch", key="amde_ed",
                    column_config={c: st.column_config.NumberColumn(c, min_value=1, max_value=10, step=1)
                                   for c in ["G", "O", "D"]})
d = ed.dropna(subset=["G", "O", "D"]).copy()
if d.empty:
    st.stop()
d["IPR"] = d["G"] * d["O"] * d["D"]
d = d.sort_values(["IPR", "G"], ascending=False)
seuil = st.slider("Seuil d'IPR déclenchant une action", 50, 500, 100, 10, key="amde_seuil")
lab = (d["Mode de défaillance"].fillna("?") + " (" + d["Cause"].fillna("?") + ")").tolist()

c1, c2 = st.columns([1.4, 1], gap="large")
with c1:
    fig = go.Figure(go.Bar(x=lab, y=d["IPR"], marker_color=[ORANGE if v >= seuil or g >= 9 else GRIS
                                                            for v, g in zip(d["IPR"], d["G"])], text=d["IPR"],
                           textposition="outside"))
    fig.add_hline(y=seuil, line=dict(color=ARDOISE, dash="dash"), annotation_text=f"seuil {seuil}")
    st.plotly_chart(layout(fig, "Pareto des IPR", "", "IPR = G × O × D", height=400, legend=False), width="stretch")
with c2:
    prio = d[(d["IPR"] >= seuil) | (d["G"] >= 9)]
    box(f"<b>{len(prio)} mode(s) prioritaire(s)</b> (IPR ≥ {seuil} ou gravité ≥ 9) : "
        + ", ".join(prio["Mode de défaillance"].astype(str)) if len(prio) else "Aucun mode au-dessus du seuil.")
    st.dataframe(d[["Mode de défaillance", "G", "O", "D", "IPR"]], hide_index=True, width="stretch")
st.download_button("Télécharger l'AMDE (CSV)", d.to_csv(index=False).encode("utf-8"), "amde.csv",
                   icon=":material/download:")

with st.expander("Grilles de cotation du cours (en anglais)", icon=":material/menu_book:"):
    try:
        sheets = read_sheets("FMEA Template & Ratings.xls")
        names = [s for s in sheets if s != "FMEA"]
        sh = st.selectbox("Grille", names, key="amde_grille")
        st.dataframe(sheets[sh], hide_index=True, width="stretch")
    except Exception:  # noqa: BLE001
        st.caption("Grilles indisponibles.")

method("""
- **IPR** (indice de priorité du risque) = Gravité × Occurrence × Détection, de 1 à 1000.
- La **détection** est cotée à l'envers : 10 = défaillance quasiment indétectable.
- Traiter en priorité les IPR élevés, mais aussi toute gravité ≥ 9 (sécurité, réglementation), quel que soit l'IPR.
- Après les actions, recoter G, O, D pour vérifier la réduction du risque.
""")
