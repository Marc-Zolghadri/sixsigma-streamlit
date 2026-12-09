# titre: Jeux de données
# icone: :material/dataset:
import io

import pandas as pd
import streamlit as st

from lib.data import list_datasets, read_sheets
from lib.ui import header

header("Jeux de données du cours", "Consulter et télécharger les fichiers d'exercices utilisés dans les calculateurs.")

files = list_datasets()
c1, c2 = st.columns([1, 2.5], gap="large")
with c1:
    q = st.text_input("Rechercher", "", key="ds_q", placeholder="ex. : capability, SPC, ANOVA…")
    shown = [f for f in files if q.lower() in f.lower()] or files
    f = st.radio(f"{len(shown)} fichier(s)", shown, key="ds_file")
with c2:
    sheets = read_sheets(f)
    st.subheader(f, divider="orange")
    tabs = st.tabs(list(sheets)) if len(sheets) > 1 else [st.container()]
    for tab, (name, df) in zip(tabs, sheets.items()):
        with tab:
            st.caption(f"{df.shape[0]} lignes × {df.shape[1]} colonnes")
            st.dataframe(df, width="stretch", height=420)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for name, df in sheets.items():
            df.to_excel(w, sheet_name=name[:31], index=False)
    base = f.rsplit(".", 1)[0]
    st.download_button("Télécharger (Excel)", buf.getvalue(), f"{base}.xlsx", icon=":material/download:", type="primary")
