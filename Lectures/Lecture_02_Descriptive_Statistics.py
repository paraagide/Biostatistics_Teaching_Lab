import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Lecture 2 | Descriptive Statistics", page_icon="📊", layout="wide")

rng = np.random.default_rng(20261215)

def disc(distribution, n, a, b):
    if distribution == "poisson":
        return rng.poisson(lam=(a + b) / 2, size=n).astype(int)
    if distribution == "binomial":
        return rng.binomial(n=b, p=0.35, size=n).astype(int)
    return rng.integers(a, b + 1, size=n)

def cont(distribution, n, low, high):
    if distribution == "normal":
        x = rng.normal((low + high) / 2, (high - low) / 6, size=n)
    elif distribution == "skewed":
        x = rng.gamma(2.2, (high - low) / 7, size=n) + low
    else:
        x = rng.uniform(low, high, size=n)
    return np.clip(x, low, high).round(1)

DATASETS = {
    "D01 · Tablets rejected per batch": ("Discrete", "Number of tablets rejected", "tablets", disc("poisson", 30, 1, 12)),
    "D02 · Adverse drug reactions per patient": ("Discrete", "Number of adverse drug reactions", "reactions", disc("poisson", 45, 0, 8)),
    "D03 · Prescriptions dispensed per hour": ("Discrete", "Number of prescriptions", "prescriptions", disc("poisson", 60, 2, 16)),
    "D04 · Colonies counted on agar plates": ("Discrete", "Number of colonies", "colonies", disc("poisson", 40, 5, 30)),
    "D05 · Doses missed by patients in a month": ("Discrete", "Number of missed doses", "doses", disc("binomial", 35, 0, 12)),
    "D06 · Prescription errors per ward per week": ("Discrete", "Number of prescription errors", "errors", disc("poisson", 50, 0, 10)),
    "D07 · Medicines prescribed per patient": ("Discrete", "Number of medicines", "medicines", disc("poisson", 25, 1, 9)),
    "D08 · Tablets in sampled packs": ("Discrete", "Number of tablets per pack", "tablets", disc("binomial", 55, 0, 30)),
    "C09 · Tablet weight": ("Continuous", "Tablet weight", "mg", cont("normal", 40, 480, 520)),
    "C10 · Disintegration time": ("Continuous", "Disintegration time", "minutes", cont("skewed", 35, 0.5, 30)),
    "C11 · Dissolution at 30 minutes": ("Continuous", "Drug dissolved", "%", cont("normal", 60, 55, 100)),
    "C12 · Particle size": ("Continuous", "Particle size", "µm", cont("skewed", 50, 1, 100)),
    "C13 · Patient body weight": ("Continuous", "Body weight", "kg", cont("normal", 30, 42, 105)),
    "C14 · Plasma drug concentration": ("Continuous", "Plasma drug concentration", "µg/mL", cont("skewed", 45, 0.1, 18)),
    "C15 · Tablet hardness": ("Continuous", "Tablet hardness", "N", cont("normal", 70, 40, 120)),
}

def ungrouped_table(values):
    s = pd.Series(values, name="Value")
    t = s.value_counts().sort_index().rename_axis("Value").reset_index(name="Frequency")
    t["Relative frequency"] = t["Frequency"] / len(s)
    t["Cumulative frequency"] = t["Frequency"].cumsum()
    return t

def grouped_table(values, width):
    lo = float(np.min(values))
    hi = float(np.max(values))
    start = np.floor(lo / width) * width
    nclass = max(1, int(np.ceil((hi - start) / width)))
    edges = start + np.arange(nclass + 1) * width
    if edges[-1] <= hi:
        edges = np.append(edges, edges[-1] + width)
    labels = [f"{a:g} – < {b:g}" for a, b in zip(edges[:-1], edges[1:])]
    bins = pd.cut(values, bins=edges, right=False, labels=labels, include_lowest=True)
    freq = pd.Series(bins).value_counts(sort=False).to_numpy()
    t = pd.DataFrame({"Class interval": labels, "Frequency": freq})
    t["Relative frequency"] = t["Frequency"] / len(values)
    t["Cumulative frequency"] = t["Frequency"].cumsum()
    return t

st.title("📊 Lecture 2 · Components of Descriptive Statistics")
st.caption("BP801T Biostatistics and Research Methodology | Interactive learning module")
st.info("Learning outcomes: explain descriptive statistics; construct grouped and ungrouped frequency distributions; select class intervals; and generate bar graphs, histograms and pie charts.")

tabs = st.tabs(["1. Descriptive statistics", "2. Frequency distributions", "3. Explore datasets", "4. Diagrammatic representation"])

with tabs[0]:
    st.header("What is descriptive statistics?")
    st.write("**Descriptive statistics** consists of methods used to organise, summarise and present collected data. It describes the observations available; by itself, it does not establish that findings apply to an entire population.")
    st.subheader("Three components of descriptive statistics")
    c1, c2, c3 = st.columns(3)
    c1.markdown("### Frequency distribution")
    c1.write("Shows how often each value or class of values occurs.")
    c2.markdown("### Central tendency")
    c2.write("Describes the centre or typical value: mean, median and mode.")
    c3.markdown("### Dispersion")
    c3.write("Describes spread or variability: range, variance and standard deviation.")
    st.divider()
    st.subheader("Measures of central tendency")
    st.markdown("**Mean**")
    st.latex(r"\bar{x}=\frac{\sum_{i=1}^{n}x_i}{n}")
    st.write("Arithmetic average; uses every observation and can be influenced by extreme values.")
    st.markdown("**Median**")
    st.write("Middle observation after arranging values in order. For an even number of observations, average the two middle values.")
    st.markdown("**Mode**")
    st.write("Most frequently occurring value. A dataset may have one mode, multiple modes or no repeated mode.")
    st.divider()
    st.subheader("Measures of dispersion")
    st.markdown("**Range**")
    st.latex(r"\mathrm{Range}=x_{\max}-x_{\min}")
    st.markdown("**Sample variance and sample standard deviation**")
    st.latex(r"s^2=\frac{\sum_{i=1}^{n}(x_i-\bar{x})^2}{n-1}")
    st.latex(r"s=\sqrt{s^2}")
    st.write("Variance is expressed in squared units; standard deviation is expressed in the original units. The sample formula uses n − 1.")
    st.warning("Two batches may have the same mean tablet weight but very different variability. Measures of centre and spread should be considered together.")

with tabs[1]:
    st.header("Frequency distribution")
    st.write("A **frequency distribution** is a tabular arrangement showing how many observations occur at each value or within each class interval.")
    left, right = st.columns(2)
    with left:
        st.subheader("Ungrouped frequency distribution")
        st.write("Lists each distinct observed value separately with its frequency.")
        st.write("Useful for small datasets or datasets with relatively few distinct values.")
    with right:
        st.subheader("Grouped frequency distribution")
        st.write("Combines observations into class intervals and counts the observations in each interval.")
        st.write("Useful for many distinct values, wide-ranging data and continuous measurements.")
    st.subheader("When should each be used?")
    st.table(pd.DataFrame([
        ["Distinct values", "Few", "Many"],
        ["Presentation", "Exact values retained", "Values summarised into intervals"],
        ["Typical use", "Small discrete datasets", "Continuous measurements or wide ranges"],
        ["Limitation", "Table may become long", "Detail within each interval is lost"],
    ], columns=["Consideration", "Ungrouped", "Grouped"]))
    st.subheader("Parts of a frequency table")
    st.write("- **Frequency (f):** number of observations in a value or class.")
    st.write("- **Relative frequency:** frequency divided by total observations.")
    st.write("- **Cumulative frequency:** running total of frequencies.")
    st.write("- **Class interval:** range of values grouped together.")
    st.write("- **Class width:** difference between consecutive lower class limits for equal-width classes.")
    st.info("The app uses lower-inclusive, upper-exclusive intervals such as 10–<20, so adjacent classes do not overlap.")

with tabs[2]:
    st.header("Explore 15 pharmaceutical and health-science datasets")
    st.write("Choose a dataset, inspect its raw observations, decide whether to use grouped or ungrouped presentation, and explore the resulting frequency table.")
    selected = st.selectbox("Choose one of the 15 datasets", list(DATASETS.keys()))
    variable_type, variable, unit, values = DATASETS[selected]
    values = np.asarray(values)
    n = len(values)
    a, b, c, d = st.columns(4)
    a.metric("Variable type", variable_type)
    b.metric("Observations", n)
    c.metric("Minimum", f"{values.min():g} {unit}")
    d.metric("Maximum", f"{values.max():g} {unit}")
    st.write(f"**Variable:** {variable} ({unit})")
    with st.expander("View raw dataset values", expanded=True):
        st.dataframe(pd.DataFrame({"Observation": np.arange(1, n + 1), variable: values}), use_container_width=True, hide_index=True)
    st.subheader("Construct your frequency distribution")
    method = st.radio("Choose a method", ["Ungrouped frequency distribution", "Grouped frequency distribution"], horizontal=True)
    if method.startswith("Ungrouped"):
        table = ungrouped_table(values)
        st.write("Each distinct observed value is listed separately.")
        st.dataframe(table.style.format({"Relative frequency": "{:.3f}"}), use_container_width=True, hide_index=True)
        st.metric("Number of distinct values", len(table))
    else:
        data_range = float(values.max() - values.min())
        suggested = max(data_range / 5, 1.0 if variable_type == "Discrete" else 0.1)
        width = st.number_input(f"Choose class width ({unit})", min_value=0.01, value=float(round(suggested, 2)), step=float(max(round(suggested / 2, 2), 0.01)), format="%.2f")
        table = grouped_table(values, width)
        st.write(f"Number of classes generated: **{len(table)}**")
        st.dataframe(table.style.format({"Relative frequency": "{:.3f}"}), use_container_width=True, hide_index=True)
        st.caption("Try a smaller class width for more detail or a larger class width for a more condensed summary.")
    st.subheader("Measures of central tendency and dispersion for this dataset")
    s = pd.Series(values)
    modes = s.mode().tolist()
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Mean", f"{s.mean():.2f}")
    m2.metric("Median", f"{s.median():.2f}")
    m3.metric("Mode", ", ".join(f"{x:g}" for x in modes[:3]))
    m4.metric("Range", f"{s.max()-s.min():.2f}")
    m5.metric("Sample SD", f"{s.std(ddof=1):.2f}")

with tabs[3]:
    st.header("Diagrammatic representation of data")
    st.write("Diagrams and graphs present data visually to help identify patterns, compare frequencies and understand proportions.")
    st.write("- **Bar graph:** compares frequencies across categories or discrete values. Bars are separated by gaps.")
    st.write("- **Histogram:** displays continuous numerical data grouped into adjoining class intervals. Bars touch.")
    st.write("- **Pie chart:** displays how a total is divided into proportions or percentages.")
    st.info("Choose the graph according to the variable and the question. A histogram is appropriate for continuous measurements; a bar graph is suitable for categories or discrete values.")
    graph_dataset = st.selectbox("Select dataset for graphing", list(DATASETS.keys()), key="graph_dataset")
    gtype, gvar, gunit, gvalues = DATASETS[graph_dataset]
    gvalues = np.asarray(gvalues)
    graph = st.radio("Choose graph type", ["Bar graph", "Histogram", "Pie chart"], horizontal=True)
    if graph == "Bar graph":
        if gtype == "Continuous":
            st.warning("For continuous measurements, use grouped intervals for this bar-graph demonstration. A histogram is usually the more appropriate graph.")
            w = st.number_input("Class width for bar graph", min_value=0.01, value=float(max((gvalues.max()-gvalues.min())/6, 0.1)), key="bar_width")
            t = grouped_table(gvalues, w)
            labels, counts = t["Class interval"].tolist(), t["Frequency"].to_numpy()
        else:
            t = ungrouped_table(gvalues)
            labels, counts = t["Value"].astype(str).tolist(), t["Frequency"].to_numpy()
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(labels, counts, edgecolor="black")
        ax.set(title=f"Bar graph: {gvar}", xlabel=f"{gvar} ({gunit})", ylabel="Frequency")
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    elif graph == "Histogram":
        bins = st.slider("Number of histogram bins", 3, 15, 7)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.hist(gvalues, bins=bins, edgecolor="black")
        ax.set(title=f"Histogram: {gvar}", xlabel=f"{gvar} ({gunit})", ylabel="Frequency")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Histogram bars touch because adjacent intervals represent a continuous numerical scale.")
    else:
        if gtype == "Continuous":
            st.warning("Continuous measurements must be grouped into intervals to make a pie chart.")
            w = st.number_input("Class width for pie chart", min_value=0.01, value=float(max((gvalues.max()-gvalues.min())/5, 0.1)), key="pie_width")
            t = grouped_table(gvalues, w)
            labels, counts = t["Class interval"].tolist(), t["Frequency"].to_numpy()
        else:
            t = ungrouped_table(gvalues)
            labels, counts = t["Value"].astype(str).tolist(), t["Frequency"].to_numpy()
        if len(labels) > 8:
            order = np.argsort(counts)[::-1]
            keep = order[:7]
            other = int(counts.sum() - counts[keep].sum())
            labels = [labels[i] for i in keep] + (["Other values"] if other else [])
            counts = np.append(counts[keep], other) if other else counts[keep]
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.pie(counts, labels=labels, autopct="%1.1f%%", startangle=90)
        ax.set_title(f"Pie chart: {gvar}")
        ax.axis("equal")
        st.pyplot(fig)
        plt.close(fig)

st.divider()
st.subheader("Lecture 2 · Quick recap")
st.write("Descriptive statistics summarises observed data. Frequency distributions organise values by counts; central tendency describes the centre; dispersion describes spread. Bar graphs, histograms and pie charts provide different visual summaries and should be selected according to the nature of the data.")
st.caption("Instructor prompt: Ask students to justify their choice of grouped or ungrouped presentation and explain what information is retained or lost.")
