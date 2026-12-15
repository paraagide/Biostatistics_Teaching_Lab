import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="Lecture 4 | Measures of Dispersion", page_icon="📉", layout="wide")

st.title("📉 Lecture 4: Measures of Dispersion")
st.caption("B.Pharm | BP801T – Biostatistics and Research Methodology")

# ----------------------------- Data loading -----------------------------
def load_data(uploaded_file):
    """Load a workbook of any filename, or the repository teaching workbook."""
    if uploaded_file is not None:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            return {"Uploaded data": pd.read_csv(uploaded_file)}
        if name.endswith((".xlsx", ".xls")):
            return pd.read_excel(uploaded_file, sheet_name=None)
        raise ValueError("Upload an Excel (.xlsx/.xls) or CSV (.csv) file.")

    candidates = [
        Path(__file__).resolve().parent.parent / "data" / "Health_Records_Teaching_Dataset.xlsx",
        Path("data/Health_Records_Teaching_Dataset.xlsx"),
    ]
    for path in candidates:
        if path.exists():
            return pd.read_excel(path, sheet_name=None)
    return None


def numeric_columns(df):
    return [
        c for c in df.columns
        if pd.api.types.is_numeric_dtype(df[c]) and c.lower() not in {"id"}
    ]


def clean_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").dropna().astype(float)


def fmt(x):
    return f"{x:,.5f}"


# ----------------------------- Teaching content -------------------------
with st.expander("1. Meaning and importance of measures of dispersion", expanded=True):
    st.markdown("""
**Measures of dispersion** describe how far observations are spread out or scattered around a
central value. Measures of central tendency tell us where the centre is; measures of dispersion
tell us how consistently the observations cluster around that centre.

**Why do we need them?**
- Two batches may have the same mean tablet weight but very different consistency.
- Two treatment groups may have the same average response but different patient-to-patient variability.
- Dispersion helps assess process consistency, biological variability, precision and risk.
- It provides context for interpreting the mean: a mean alone can hide substantial variability.
- It is used in statistical inference, quality control, confidence intervals and comparison of datasets.
""")
    st.markdown("""
| Measure | Meaning | Main use / interpretation |
|---|---|---|
| Range | Maximum − minimum | Quick description of the total spread; strongly affected by extremes |
| Interquartile range (IQR) | Q3 − Q1 | Spread of the middle 50%; resistant to extreme values |
| Quartile deviation | (Q3 − Q1) / 2 | Half the interquartile range |
| Mean deviation | Average absolute deviation from a chosen centre | Average distance from the centre, in original units |
| Variance | Average squared deviation from the mean | Quantifies spread in squared units; foundation for many statistical methods |
| Standard deviation (SD) | Square root of variance | Typical scale of spread around the mean, in original units |
| Coefficient of variation (CV) | SD / mean × 100% | Relative variability; useful for comparing variability across different scales when the mean is meaningful and non-zero |
""")

with st.expander("2. Range: meaning, formula and worked example"):
    st.markdown("The **range** is the difference between the largest and smallest observations.")
    st.latex(r"R=X_{\max}-X_{\min}")
    st.markdown("""
**Symbols:** \(R\) = range; \(X_{\\max}\) = maximum observation; \(X_{\\min}\) = minimum observation.

**Example:** For tablet weights (mg): 498, 501, 502, 504, 505,
\\[
R=505-498=7\\text{ mg}
\\]
The range is simple and quick, but it uses only two observations and can change greatly if one
extreme value is present.
""")

with st.expander("3. Variance: meaning and formulae"):
    st.markdown("""
Variance measures the average squared distance of observations from their arithmetic mean.
Squaring prevents positive and negative deviations from cancelling and gives greater weight to
larger deviations.
""")
    st.markdown("**Population variance** (when the complete population is available):")
    st.latex(r"\sigma^2=\frac{\sum_{i=1}^{N}(x_i-\mu)^2}{N}")
    st.markdown("""
- \\(\\sigma^2\\): population variance.
- \\(x_i\\): the i-th population observation.
- \\(\\mu\\): population mean.
- \\(N\\): number of observations in the population.
- \\(\\sum\\): sum over all N observations.
""")
    st.markdown("**Sample variance** (usual estimator of population variance):")
    st.latex(r"s^2=\frac{\sum_{i=1}^{n}(x_i-\bar{x})^2}{n-1}")
    st.markdown("""
- \\(s^2\\): sample variance.
- \\(x_i\\): the i-th sample observation.
- \\(\\bar{x}\\): sample mean, calculated from the n sample observations.
- \\(n\\): sample size.
- \\(n-1\\): degrees of freedom for estimating variance after estimating the sample mean.
""")
    st.info("Variance is expressed in squared units. For example, if weight is measured in mg, variance is in mg².")

with st.expander("4. Standard deviation: meaning and formulae"):
    st.markdown("""
Standard deviation is the positive square root of variance. It expresses spread in the same units
as the original observations and is therefore often easier to interpret than variance.
""")
    st.markdown("**Population standard deviation:**")
    st.latex(r"\sigma=\sqrt{\frac{\sum_{i=1}^{N}(x_i-\mu)^2}{N}}")
    st.markdown("**Sample standard deviation:**")
    st.latex(r"s=\sqrt{\frac{\sum_{i=1}^{n}(x_i-\bar{x})^2}{n-1}}")
    st.markdown("""
The population formula uses N when all population values and the population mean are known.
The usual sample formula uses n − 1 in the variance denominator when the sample mean estimates
the unknown population mean.
""")
    st.markdown("**Worked example:** Data = 2, 4, 6. Mean = 4. Squared deviations = 4, 0, 4.")
    st.latex(r"s^2=\frac{4+0+4}{3-1}=4,\qquad s=\sqrt{4}=2")
    st.caption("This example uses the sample variance and sample SD.")

with st.expander("5. Why is n − 1 used? Degrees of freedom explained"):
    st.markdown("""
When the population mean is unknown, we first estimate it using the sample mean. Once the sample
mean is fixed, the deviations from it must add to zero.

The sum of deviations from the sample mean is therefore:

""")
    st.latex(r"\boxed{\sum_{i=1}^{n}(x_i-\bar{x})=0}")
    st.markdown("The same relationship can be written by expanding the summation:")
    st.latex(r"(x_1-\bar{x})+(x_2-\bar{x})+\cdots+(x_n-\bar{x})=0")
    st.markdown("""
Therefore, only **n − 1 deviations are free to vary**. If the first n − 1 deviations are known,
the final deviation is forced to take the value that makes their sum zero. This is the idea behind
the n − 1 degrees of freedom.

Dividing by n tends to underestimate the population variance on average because the same sample
was used to estimate its mean, making the squared deviations systematically smaller. Dividing by
n − 1 corrects this bias: the sample variance \\(s^2\\) is an unbiased estimator of population
variance under random sampling assumptions.

Dividing by n − 2 overcorrects and generally produces an upward-biased estimate. It is not the
usual denominator for ordinary sample variance.
""")
    st.warning("Important distinction: n − 1 makes the sample variance unbiased. The square root, sample SD s, is not exactly an unbiased estimator of population SD σ, although it is commonly used.")

# ----------------------------- Data source ------------------------------
st.divider()
st.subheader("Interactive dataset")
st.write("Choose the common repository dataset or upload your own Excel/CSV file. The filename can be anything.")
uploaded = st.file_uploader(
    "Upload an Excel (.xlsx/.xls) or CSV (.csv) file (optional)",
    type=["xlsx", "xls", "csv"],
    key="lecture4_upload"
)

try:
    workbook = load_data(uploaded)
except Exception as exc:
    st.error(f"Unable to read this file: {exc}")
    st.stop()

if workbook is None:
    st.info("No repository workbook was found. Upload an Excel or CSV file to begin.")
    st.stop()

sheet = st.selectbox("Select worksheet", list(workbook.keys()), key="lecture4_sheet")
df = workbook[sheet].copy()
st.success(f"Loaded {len(df):,} rows and {len(df.columns)} columns from {sheet}.")
with st.expander("Preview data"):
    st.dataframe(df.head(10), use_container_width=True)

cols = numeric_columns(df)
if not cols:
    st.error("No numeric variables were found. Select a dataset containing at least one numeric column.")
    st.stop()

# ----------------------------- Practical: range -------------------------
st.divider()
st.header("Practical 1: Calculate the range")
col_range = st.selectbox("Choose a numerical variable", cols, key="range_col")
series_range = clean_numeric(df, col_range)
if len(series_range) < 2:
    st.warning("This variable has fewer than two valid observations.")
else:
    max_n = len(series_range)
    n_range = st.number_input("Number of observations to sample", min_value=2, max_value=max_n,
                              value=min(20, max_n), step=1, key="range_n")
    sample_range = series_range.sample(n=int(n_range)).reset_index(drop=True)
    with st.expander("View sampled observations"):
        st.dataframe(pd.DataFrame({col_range: sample_range}), use_container_width=True)
    correct_range = float(sample_range.max() - sample_range.min())
    student_range = st.number_input("Enter your calculated range", value=0.0, format="%.5f", key="range_answer")
    if st.button("Check range", key="range_check"):
        st.session_state["range_checked"] = True
        st.session_state["range_student"] = student_range
    if st.session_state.get("range_checked"):
        st.write(f"Minimum = {sample_range.min():.5f}; Maximum = {sample_range.max():.5f}")
        st.write(f"Correct range = {correct_range:.5f}")
        if np.isclose(st.session_state["range_student"], correct_range, rtol=0.005, atol=0.0001):
            st.success("Correct! Range = maximum − minimum.")
        else:
            st.warning("Not quite. Identify the smallest and largest sampled values, then subtract.")

# ----------------------------- Practical: variance and SD ---------------
st.divider()
st.header("Practical 2: Calculate variance and standard deviation")
col_sd = st.selectbox("Choose a numerical variable", cols, key="sd_col")
series_sd = clean_numeric(df, col_sd)
max_n_sd = len(series_sd)
n_sd = st.number_input("Number of observations to sample", min_value=2, max_value=max_n_sd,
                       value=min(20, max_n_sd), step=1, key="sd_n")
sample_sd = series_sd.sample(n=int(n_sd)).reset_index(drop=True)
with st.expander("View sampled observations"):
    st.dataframe(pd.DataFrame({col_sd: sample_sd}), use_container_width=True)

calculation_type = st.radio(
    "Which variance convention are you practising?",
    ["Sample variance and sample SD (n − 1)", "Population variance and population SD (n)"],
    horizontal=False,
    key="sd_convention"
)
denom = len(sample_sd)-1 if calculation_type.startswith("Sample") else len(sample_sd)
mean_sample = float(sample_sd.mean())
ss = float(((sample_sd - mean_sample) ** 2).sum())
variance_correct = ss / denom
sd_correct = float(np.sqrt(variance_correct))

st.markdown("**Formula used**")
if calculation_type.startswith("Sample"):
    st.latex(r"s^2=\frac{\sum(x_i-\bar{x})^2}{n-1},\qquad s=\sqrt{s^2}")
else:
    st.latex(r"\sigma^2=\frac{\sum(x_i-\mu)^2}{N},\qquad \sigma=\sqrt{\sigma^2}")

c1, c2 = st.columns(2)
with c1:
    student_var = st.number_input("Enter your calculated variance", value=0.0, format="%.5f", key="variance_answer")
with c2:
    student_sd = st.number_input("Enter your calculated standard deviation", value=0.0, format="%.5f", key="sd_answer")

if st.button("Check variance and SD", key="variance_sd_check"):
    st.session_state["variance_sd_checked"] = True
    st.session_state["variance_student"] = student_var
    st.session_state["sd_student"] = student_sd

if st.session_state.get("variance_sd_checked"):
    st.markdown("**App calculation and feedback**")
    st.write(f"Sample mean = {mean_sample:.5f}")
    st.write(f"Sum of squared deviations = {ss:.5f}")
    st.write(f"Denominator = {denom}")
    st.write(f"Correct variance = {variance_correct:.5f}")
    st.write(f"Correct standard deviation = {sd_correct:.5f}")
    var_ok = np.isclose(st.session_state["variance_student"], variance_correct, rtol=0.005, atol=0.0001)
    sd_ok = np.isclose(st.session_state["sd_student"], sd_correct, rtol=0.005, atol=0.0001)
    if var_ok and sd_ok:
        st.success("Excellent! Both variance and standard deviation are correct.")
    else:
        if not var_ok:
            st.warning("Variance needs checking. Square each deviation from the sample mean, add them, then divide by the selected denominator.")
        if not sd_ok:
            st.warning("Standard deviation needs checking. Take the positive square root of the variance.")

# ----------------------------- Demonstration: degrees of freedom --------
st.divider()
st.header("Practical 3: Why do we divide by n − 1?")
st.markdown("""
This demonstration treats the complete numeric column in the repository/uploaded file as the
**reference population**. It calculates the population variance using all available valid values.
Then it repeatedly draws random samples and calculates variance using n, n − 1 and n − 2.
""")
col_df = st.selectbox("Select a variable for the degrees-of-freedom demonstration", cols, key="df_col")
population = clean_numeric(df, col_df).to_numpy()
if len(population) < 5:
    st.warning("At least five valid observations are needed for this demonstration.")
else:
    pop_mean = float(np.mean(population))
    pop_var = float(np.mean((population-pop_mean)**2))
    pop_sd = float(np.sqrt(pop_var))
    st.write(f"Reference population size = **{len(population):,}**")
    a, b, c = st.columns(3)
    a.metric("Population mean", f"{pop_mean:.4f}")
    b.metric("Population variance", f"{pop_var:.4f}")
    c.metric("Population SD", f"{pop_sd:.4f}")

    sample_size = st.slider("Choose sample size (n)", min_value=3, max_value=min(100, len(population)),
                            value=min(10, len(population)), key="df_sample_size")
    repetitions = st.select_slider("Number of repeated random samples",
                                   options=[50, 100, 250, 500, 1000],
                                   value=250, key="df_repetitions")
    seed = st.number_input("Random seed (change it to generate another experiment)",
                           min_value=0, max_value=999999, value=42, step=1, key="df_seed")
    if st.button("Run repeated-sampling experiment", key="run_df_experiment"):
        rng = np.random.default_rng(int(seed))
        estimates = {"Divide by n": [], "Divide by n − 1": [], "Divide by n − 2": []}
        for _ in range(int(repetitions)):
            sample = rng.choice(population, size=int(sample_size), replace=False)
            sample_mean = sample.mean()
            ss_sample = np.sum((sample-sample_mean)**2)
            estimates["Divide by n"].append(ss_sample/sample_size)
            estimates["Divide by n − 1"].append(ss_sample/(sample_size-1))
            estimates["Divide by n − 2"].append(ss_sample/(sample_size-2))
        summary = pd.DataFrame({
            "Denominator": list(estimates.keys()),
            "Mean of estimated variances": [np.mean(v) for v in estimates.values()],
            "Bias vs reference population variance": [np.mean(v)-pop_var for v in estimates.values()],
            "Mean absolute error": [np.mean(np.abs(np.asarray(v)-pop_var)) for v in estimates.values()]
        })
        st.session_state["df_experiment_summary"] = summary
        st.session_state["df_experiment_estimates"] = estimates
        st.session_state["df_experiment_population_variance"] = pop_var
        st.session_state["df_experiment_n"] = int(sample_size)
        st.session_state["df_experiment_reps"] = int(repetitions)

    if "df_experiment_summary" in st.session_state:
        summary = st.session_state["df_experiment_summary"]
        st.markdown("### Results across repeated samples")
        st.dataframe(summary.style.format({
            "Mean of estimated variances": "{:.5f}",
            "Bias vs reference population variance": "{:+.5f}",
            "Mean absolute error": "{:.5f}"
        }), use_container_width=True)
        fig, ax = plt.subplots()
        labels = summary["Denominator"].tolist()
        means = summary["Mean of estimated variances"].to_numpy()
        ax.bar(labels, means)
        ax.axhline(st.session_state["df_experiment_population_variance"], linestyle="--",
                   label="Reference population variance")
        ax.set_ylabel("Average estimated variance")
        ax.set_title("Average variance estimate across repeated samples")
        ax.tick_params(axis="x", rotation=10)
        ax.legend()
        st.pyplot(fig)
        plt.close(fig)

        st.markdown("""
**How to interpret the experiment**
- Dividing by **n** generally gives a value below the reference population variance on average.
- Dividing by **n − 1** should bring the average sample variance close to the reference population variance.
- Dividing by **n − 2** generally gives a value above the reference variance because it corrects too much.

The key lesson is not that every individual sample using n − 1 will be closer. Individual samples
vary. The important result is that, across repeated random samples, the average variance using n − 1
is centred on the population variance (under the usual random-sampling assumptions).
""")
        with st.expander("Inspect one sample and its three variance calculations"):
            rng = np.random.default_rng(int(seed)+1)
            one = rng.choice(population, size=int(st.session_state["df_experiment_n"]), replace=False)
            one_mean = one.mean()
            one_ss = np.sum((one-one_mean)**2)
            one_table = pd.DataFrame({
                "Observation": one,
                "Deviation from sample mean": one-one_mean,
                "Squared deviation": (one-one_mean)**2
            })
            st.dataframe(one_table, use_container_width=True)
            one_results = pd.DataFrame({
                "Denominator": ["n", "n − 1", "n − 2"],
                "Variance": [
                    one_ss/len(one),
                    one_ss/(len(one)-1),
                    one_ss/(len(one)-2)
                ]
            })
            st.dataframe(one_results, use_container_width=True)
            st.caption(f"One sample's sum of squared deviations = {one_ss:.5f}; sample mean = {one_mean:.5f}. A single sample does not establish which estimator is unbiased; the repeated-sampling comparison does.")

st.divider()
st.markdown("""
### Key learning points
1. Range gives a quick but extreme-value-sensitive measure of spread.
2. Variance is based on squared deviations from the mean.
3. Standard deviation is the square root of variance and is expressed in the original units.
4. Use N for a complete population variance and n − 1 for the usual unbiased sample variance.
5. Degrees of freedom arise because estimating the sample mean imposes one constraint on the deviations.
""")
