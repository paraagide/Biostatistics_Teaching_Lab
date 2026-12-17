import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="Lecture 3 | Measures of Central Tendency", page_icon="📊", layout="wide")

st.title("📊 Lecture 3: Measures of Central Tendency")
st.caption("Biostatistics and Research Methodology | Interactive learning module")

# ----------------------------- Helpers ---------------------------------
def load_workbook(uploaded_file):
    """Load any-named Excel or CSV file; retain the repository workbook as fallback."""
    if uploaded_file is not None:
        filename = uploaded_file.name.lower()
        if filename.endswith(".csv"):
            return {"Uploaded data": pd.read_csv(uploaded_file)}
        if filename.endswith((".xlsx", ".xls")):
            return pd.read_excel(uploaded_file, sheet_name=None)
        raise ValueError("Please upload an Excel (.xlsx/.xls) or CSV (.csv) file.")

    default_path = Path("data/Health_Records_Teaching_Dataset.xlsx")
    if default_path.exists():
        return pd.read_excel(default_path, sheet_name=None)
    return None

def sample_column(data, column, n, numeric=True, state_key="sample"):
    """Keep the same random sample across Streamlit reruns.

    A new sample is generated only on first use or when the student clicks
    the explicit refresh button for that exercise.
    """
    sample_key = f"{state_key}_data"
    meta_key = f"{state_key}_meta"
    refresh = st.button(
        "Generate / refresh random sample",
        key=f"{state_key}_refresh"
    )

    if refresh or sample_key not in st.session_state:
        series = data[column].dropna()
        if numeric:
            series = pd.to_numeric(series, errors="coerce").dropna()
        sample_n = min(int(n), len(series))
        st.session_state[sample_key] = (
            series.sample(n=sample_n, random_state=None).reset_index(drop=True)
        )
        st.session_state[meta_key] = {
            "column": column,
            "n": sample_n,
            "numeric": numeric
        }

    sample = st.session_state[sample_key]
    meta = st.session_state[meta_key]

    if meta["column"] != column or meta["n"] != min(int(n), len(data[column].dropna())):
        st.info(
            f"The current sample is still from **{meta['column']}** "
            f"({meta['n']} observations). Click **Generate / refresh random sample** "
            "to apply your new variable or sample-size selection."
        )
    else:
        st.caption(
            f"Current sample: {meta['n']} observations from **{meta['column']}**. "
            "It will remain unchanged while you enter answers."
        )

    return sample.copy()

def grouped_table(values, lower, upper, width):
    values = np.asarray(values, dtype=float)
    if width <= 0:
        raise ValueError("Class width must be greater than zero.")
    if lower > values.min() or upper < values.max() or lower >= upper:
        raise ValueError(
            f"Class limits must cover the sample range ({values.min():.3f} to {values.max():.3f})."
        )
    edges = list(np.arange(lower, upper, width, dtype=float))
    if not edges or edges[0] != lower:
        edges = [float(lower)] + edges
    if edges[-1] < upper:
        edges.append(float(upper))
    else:
        edges[-1] = float(upper)
    edges = np.unique(np.asarray(edges, dtype=float))
    if len(edges) < 2:
        edges = np.array([lower, upper], dtype=float)
    # right=False gives [a,b); include the final upper endpoint in the last class
    cats = pd.cut(values, bins=edges, right=False, include_lowest=True)
    freq = pd.Series(cats).value_counts(sort=False)
    if len(freq) and values.max() == edges[-1]:
        freq.iloc[-1] += np.sum(values == edges[-1])
    marks = [(edges[i] + edges[i+1]) / 2 for i in range(len(edges)-1)]
    table = pd.DataFrame({
