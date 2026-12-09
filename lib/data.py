"""Sources de données communes : jeux du cours, fichier importé, valeurs collées."""
from pathlib import Path
import re
import warnings

import numpy as np
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EXTS = {".xls", ".xlsx", ".csv"}

SRC_COURS = "Jeu de données du cours"
SRC_FICHIER = "Importer un fichier"
SRC_COLLER = "Saisir / coller des valeurs"


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(axis=1, how="all").dropna(axis=0, how="all")
    df.columns = [str(c).strip() if not str(c).startswith("Unnamed") else f"Colonne {i + 1}"
                  for i, c in enumerate(df.columns)]
    seen, cols = {}, []
    for c in df.columns:
        if c in seen:
            seen[c] += 1
            cols.append(f"{c} ({seen[c]})")
        else:
            seen[c] = 0
            cols.append(c)
    df.columns = cols
    return df.reset_index(drop=True)


def _norm(name: str | None) -> str | None:
    """« Capability-CD.XLS » -> « Capability-CD » (les jeux sont stockés en dossiers de CSV)."""
    if name is None:
        return None
    p = Path(name)
    return p.stem if p.suffix.lower() in EXTS else name


def list_datasets() -> list[str]:
    """Jeux du cours : un dossier par classeur, un fichier CSV par feuille (« 01 - Nom de feuille.csv »)."""
    return sorted((p.name for p in DATA_DIR.iterdir() if p.is_dir()), key=str.lower)


@st.cache_data(show_spinner=False)
def read_sheets(name: str) -> dict[str, pd.DataFrame]:
    folder = DATA_DIR / _norm(name)
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for f in sorted(folder.glob("*.csv")):
            sheet = re.sub(r"^\d+\s*-\s*", "", f.stem)
            df = _clean(pd.read_csv(f, low_memory=False))
            if not df.empty:
                out[sheet] = df
    return out


def _read_csv(raw: bytes) -> pd.DataFrame:
    text = raw.decode("utf-8-sig", errors="replace")
    first = text.splitlines()[0] if text else ""
    sep = ";" if first.count(";") > first.count(",") else ("\t" if "\t" in first else ",")
    from io import StringIO
    decimal = "," if sep == ";" else "."
    return pd.read_csv(StringIO(text), sep=sep, decimal=decimal)


def _read_upload(up) -> dict[str, pd.DataFrame]:
    name = up.name.lower()
    raw = up.getvalue()
    from io import BytesIO
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if name.endswith(".csv") or name.endswith(".txt"):
            return {"Données": _clean(_read_csv(raw))}
        sheets = pd.read_excel(BytesIO(raw), sheet_name=None)
    return {k: _clean(v) for k, v in sheets.items() if not _clean(v).empty}


def parse_values(text: str) -> np.ndarray:
    text = text.strip()
    if not text:
        return np.array([])
    if re.search(r"[\s;]", text):
        tokens = re.split(r"[\s;]+", text)
        tokens = [t.replace(",", ".") for t in tokens]
    else:
        tokens = text.split(",")
    vals = []
    for t in tokens:
        t = t.strip()
        if not t:
            continue
        try:
            vals.append(float(t))
        except ValueError:
            pass
    return np.array(vals, dtype=float)


def numeric_columns(df: pd.DataFrame, min_n: int = 2) -> list[str]:
    out = []
    for c in df.columns:
        s = pd.to_numeric(df[c], errors="coerce")
        if s.notna().sum() >= min_n:
            out.append(c)
    return out


def as_numeric(df: pd.DataFrame, col: str) -> pd.Series:
    return pd.to_numeric(df[col], errors="coerce").dropna()


def table_input(key: str, default_file: str | None = None, default_sheet: str | None = None,
                label: str = "Source des données") -> tuple[pd.DataFrame | None, str]:
    """Choix d'un tableau : jeu du cours ou fichier importé. Renvoie (DataFrame, nom)."""
    src = st.radio(label, [SRC_COURS, SRC_FICHIER], horizontal=True, key=f"{key}_src")
    return _table_from_mode(key, src, default_file, default_sheet)


def series_input(key: str, label: str = "Données", default_file: str | None = None,
                 default_sheet: str | None = None, default_col: str | None = None,
                 default_text: str = "") -> pd.Series | None:
    """Une série numérique depuis un jeu du cours, un fichier ou une saisie."""
    src = st.radio(label, [SRC_COURS, SRC_FICHIER, SRC_COLLER], horizontal=True, key=f"{key}_mode")
    if src == SRC_COLLER:
        txt = st.text_area("Valeurs (séparées par des espaces, retours à la ligne ou ;)",
                           value=default_text, height=110, key=f"{key}_txt")
        v = parse_values(txt)
        if len(v) == 0:
            return None
        st.caption(f"{len(v)} valeurs lues.")
        return pd.Series(v, name="Valeurs saisies")
    df, _ = _table_from_mode(key, src, default_file, default_sheet)
    if df is None:
        return None
    cols = numeric_columns(df)
    if not cols:
        st.warning("Aucune colonne numérique dans cette feuille.")
        return None
    cidx = cols.index(default_col) if default_col in cols else 0
    c = st.selectbox("Colonne", cols, index=cidx, key=f"{key}_col")
    s = as_numeric(df, c)
    s.name = c
    return s


def _table_from_mode(key, src, default_file, default_sheet):
    """Variante de table_input quand le mode est déjà choisi (pas de radio)."""
    if src == SRC_COURS:
        files = list_datasets()
        default_file = _norm(default_file)
        idx = files.index(default_file) if default_file in files else 0
        f = st.selectbox("Fichier", files, index=idx, key=f"{key}_file")
        sheets, name = read_sheets(f), f
    else:
        up = st.file_uploader("Fichier CSV ou Excel", type=["csv", "txt", "xls", "xlsx"], key=f"{key}_up")
        if up is None:
            st.info("Importez un fichier CSV (séparateur , ou ;) ou Excel, avec les noms de colonnes en première ligne.")
            return None, ""
        try:
            sheets, name = _read_upload(up), up.name
        except Exception as e:  # noqa: BLE001
            st.error(f"Lecture impossible : {e}")
            return None, ""
    if not sheets:
        return None, name
    names = list(sheets)
    sidx = names.index(default_sheet) if default_sheet in names else 0
    sh = st.selectbox("Feuille", names, index=sidx, key=f"{key}_sheet_{name}") if len(names) > 1 else names[0]
    df = sheets[sh]
    with st.expander(f"Aperçu des données ({len(df)} lignes)", icon=":material/table:"):
        st.dataframe(df, height=220, width="stretch")
    return df, name


def groups_input(key: str, default_file: str | None = None, default_sheet: str | None = None,
                 min_groups: int = 2, max_groups: int | None = 2,
                 defaults: tuple | None = None, stacked: bool = False) -> dict[str, pd.Series] | None:
    """Plusieurs échantillons : colonnes séparées, ou colonne de valeurs + colonne de groupes."""
    df, _ = table_input(key, default_file, default_sheet)
    if df is None:
        return None
    layout = st.radio("Disposition", ["Un échantillon par colonne", "Valeurs + colonne de groupe (empilé)"],
                      index=1 if stacked else 0, horizontal=True, key=f"{key}_layout")
    ncols = numeric_columns(df)
    if layout.startswith("Un"):
        dflt = [c for c in (defaults or ()) if c in ncols] or ncols[:min_groups]
        sel = st.multiselect("Colonnes (une par échantillon)", ncols, default=dflt,
                             max_selections=max_groups, key=f"{key}_cols")
        groups = {c: as_numeric(df, c) for c in sel}
    else:
        c1, c2 = st.columns(2)
        dv = defaults[0] if defaults and defaults[0] in ncols else (ncols[0] if ncols else None)
        val = c1.selectbox("Colonne des valeurs", ncols, index=ncols.index(dv) if dv in ncols else 0,
                           key=f"{key}_val")
        others = [c for c in df.columns if c != val]
        dg = defaults[1] if defaults and len(defaults) > 1 and defaults[1] in others else None
        grp = c2.selectbox("Colonne des groupes", others, index=others.index(dg) if dg in others else 0,
                           key=f"{key}_grp")
        sub = pd.DataFrame({"v": pd.to_numeric(df[val], errors="coerce"), "g": df[grp]}).dropna()
        groups = {str(g): d["v"].reset_index(drop=True) for g, d in sub.groupby("g", sort=True)}
        if max_groups and len(groups) > max_groups:
            keep = st.multiselect("Groupes à comparer", list(groups), default=list(groups)[:max_groups],
                                  max_selections=max_groups, key=f"{key}_keep")
            groups = {g: groups[g] for g in keep}
    if len(groups) < min_groups:
        st.warning(f"Sélectionnez au moins {min_groups} échantillons.")
        return None
    small = [g for g, s in groups.items() if len(s) < 2]
    if small:
        st.warning(f"Échantillon(s) avec moins de 2 valeurs : {', '.join(small)}")
        return None
    return groups
