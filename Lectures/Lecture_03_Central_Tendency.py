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
        "Class interval": [f"{edges[i]:g} – {edges[i+1]:g}" for i in range(len(edges)-1)],
        "Lower limit": edges[:-1],
        "Upper limit": edges[1:],
        "Class mark (x)": marks,
        "Frequency (f)": freq.to_numpy()
    })
    table["Cumulative frequency"] = table["Frequency (f)"].cumsum()
    table["f × x"] = table["Frequency (f)"] * table["Class mark (x)"]
    return table

def grouped_mean(table, method, assumed_mean=None, class_width=None):
    f = table["Frequency (f)"].to_numpy(dtype=float)
    x = table["Class mark (x)"].to_numpy(dtype=float)
    total_f = f.sum()
    if total_f == 0:
        return np.nan, None
    if method == "Direct method":
        fx = f * x
        return fx.sum() / total_f, {"Σfx": fx.sum(), "Σf": total_f}
    A = float(assumed_mean)
    d = x - A
    if method == "Assumed mean method":
        fd = f * d
        return A + fd.sum()/total_f, {"A": A, "Σfd": fd.sum(), "Σf": total_f}
    h = float(class_width)
    u = d / h
    fu = f * u
    return A + h * fu.sum()/total_f, {"A": A, "h": h, "Σfu": fu.sum(), "Σf": total_f}

def grouped_median(table):
    f = table["Frequency (f)"].to_numpy(dtype=float)
    cf = np.cumsum(f)
    N = f.sum()
    idx = int(np.searchsorted(cf, N/2, side="left"))
    row = table.iloc[idx]
    L = float(row["Lower limit"])
    h = float(row["Upper limit"] - row["Lower limit"])
    cf_prev = float(cf[idx-1]) if idx > 0 else 0.0
    fm = float(f[idx])
    if fm == 0:
        return np.nan, None
    result = L + ((N/2 - cf_prev)/fm)*h
    return result, {"L": L, "N": N, "cf": cf_prev, "fm": fm, "h": h}

def grouped_mode(table):
    f = table["Frequency (f)"].to_numpy(dtype=float)
    idx = int(np.argmax(f))
    if len(f) < 3 or idx == 0 or idx == len(f)-1:
        return np.nan, None, idx
    row = table.iloc[idx]
    L = float(row["Lower limit"])
    h = float(row["Upper limit"] - row["Lower limit"])
    f1 = float(f[idx])
    f0 = float(f[idx-1])
    f2 = float(f[idx+1])
    denom = 2*f1 - f0 - f2
    if denom == 0:
        return np.nan, None, idx
    result = L + ((f1-f0)/denom)*h
    return result, {"L": L, "f1": f1, "f0": f0, "f2": f2, "h": h}, idx

def show_check(label, correct, tolerance=0.02):
    answer = st.number_input(label, value=0.0, format="%.4f", key=f"answer_{label}")
    if st.button("Check my answer", key=f"check_{label}"):
        st.session_state[f"checked_{label}"] = True
        st.session_state[f"student_{label}"] = answer
    if st.session_state.get(f"checked_{label}", False):
        student = st.session_state.get(f"student_{label}", answer)
        if np.isfinite(correct) and abs(student-correct) <= max(tolerance, abs(correct)*0.005):
            st.success("Correct. Your answer is within the accepted rounding tolerance.")
        else:
            st.warning(f"Not quite. The app-calculated answer is **{correct:.4f}**.")

# ----------------------------- Teaching notes ---------------------------
with st.expander("1. What is central tendency and why do we use it?", expanded=True):
    st.markdown("""
**Central tendency** describes the centre or typical value of a dataset. It provides a single
representative value that helps summarise many observations.

We use measures of central tendency to:
- summarise a large set of observations;
- compare groups, batches, treatments or patient populations;
- communicate a typical result clearly; and
- provide a starting point for further statistical analysis.

The three commonly used measures are **mean, median and mode**. They describe the centre in
different ways, so they are not interchangeable in every situation.
""")
    st.markdown("""
| Measure | Basic meaning | Often useful when |
|---|---|---|
| Mean | Arithmetic average | Numerical data without extreme distortion |
| Median | Middle observation after ordering | Data are skewed or contain extreme values |
| Mode | Most frequent value/category | The most common category, response or value is of interest |
""")

with st.expander("2. Mean: definition, strengths and limitations"):
    st.latex(r"\bar{x}=\frac{\sum x_i}{n}")
    st.markdown("""
The **arithmetic mean** is the sum of all observations divided by the number of observations.

**Good situations**
- Tablet weights from a process that is reasonably stable and has no unusual extreme values.
- Assay results from replicate measurements when the distribution is reasonably symmetric.

**Situations where the mean may be misleading**
- Length of hospital stay when a few patients stay for exceptionally long periods.
- Monthly medicine expenditure when a small number of patients have exceptionally high costs.

The mean uses every observation, but it is sensitive to extreme values. In skewed data, report the
median and an appropriate measure of spread as well.
""")

with st.expander("3. Mean for grouped data: three calculation methods"):
    st.markdown("For grouped data, each class is represented by its class mark, x.")
    st.markdown("**Direct method**")
    st.latex(r"\bar{x}=\frac{\sum fx}{\sum f}")
    st.markdown("""
    **Meaning of the components**
    - \\(\\bar{x}\\): estimated arithmetic mean of the grouped data.
    - \\(f\\): frequency (number of observations) in a class.
    - \\(x\\): class mark or midpoint of a class, calculated as (lower class boundary + upper class boundary) / 2.
    - \\(fx\\): product of the class frequency and its class mark.
    - \\(\\sum fx\\): sum of the frequency × class-mark products across all classes.
    - \\(\\sum f\\): total frequency, or total number of observations.
    """)
    st.markdown("**Assumed mean method**")
    st.latex(r"\bar{x}=A+\frac{\sum fd}{\sum f}")
    st.latex(r"d=x-A")
    st.markdown("""
    **Meaning of the components**
    - \\(\\bar{x}\\): estimated arithmetic mean.
    - \\(A\\): assumed mean, usually selected as a convenient class mark (often near the centre of the distribution).
    - \\(x\\): class mark of a class.
    - \\(d\\): deviation of a class mark from the assumed mean.
    - \\(f\\): frequency of the class.
    - \\(fd\\): product of the class frequency and its deviation.
    - \\(\\sum fd\\): algebraic sum of all frequency × deviation products.
    - \\(\\sum f\\): total frequency.

    This method is convenient when class marks are relatively large or calculations using the direct
    method would involve lengthy multiplication. The assumed mean is a reference value; it does not
    change the final mean.
    """)
    st.markdown("**Step-deviation method**")
    st.latex(r"\bar{x}=A+h\left(\frac{\sum fu}{\sum f}\right)")
    st.latex(r"u=\frac{x-A}{h}")
    st.markdown("""
    **Meaning of the components**
    - \\(\\bar{x}\\): estimated arithmetic mean.
    - \\(A\\): assumed mean, generally chosen as a convenient class mark.
    - \\(h\\): common class width (the equal interval size used to form the classes).
    - \\(x\\): class mark.
    - \\(u\\): step-deviation, obtained by dividing the deviation from the assumed mean by the common class width.
    - \\(f\\): frequency of the class.
    - \\(fu\\): product of class frequency and step-deviation.
    - \\(\\sum fu\\): sum of the frequency × step-deviation products.
    - \\(\\sum f\\): total frequency.

    This method is especially convenient when class intervals have equal widths and the deviations
    from the assumed mean are multiples of that common width. It reduces the size of the numbers
    used in the calculation. If class widths are unequal, this simple step-deviation form is generally
    not appropriate.
    """)
    st.markdown("""
    **Choosing among the three methods:** all three calculate the same grouped-data mean when applied
    correctly. Choose the direct method when the class marks are easy to work with, the assumed mean
    method when subtracting a convenient reference value simplifies the arithmetic, and step-deviation
    when equal class widths allow the deviations to be reduced to small integers.
    """)

with st.expander("4. Median: definition and formulae"):
    st.markdown("""
    The **median** is the middle observation after arranging the data in ascending or descending order.
    It divides the ordered observations into two halves.

    **For ungrouped data**
    - Odd n: median is the observation at position (n + 1)/2.
    - Even n: median is the average of observations at positions n/2 and (n/2) + 1.

    **For grouped continuous data**
    """)
    st.latex(r"\mathrm{Median}=L+\left(\frac{\frac{N}{2}-cf}{f_m}\right)h")
    st.markdown("""
    **Meaning of the components**
    - \\(L\\): lower class boundary of the median class (the class containing the N/2-th observation).
    - \\(N\\): total frequency, \\(\\sum f\\), across all classes.
    - \\(N/2\\): halfway position in the cumulative frequency distribution.
    - \\(cf\\): cumulative frequency of the class immediately before the median class.
    - \\(f_m\\): frequency of the median class.
    - \\(h\\): width of the median class (upper boundary − lower boundary).
    - \\(\\mathrm{Median}\\): estimated median, obtained by interpolation within the median class.

    The median is often a better summary than the mean for skewed distributions, income or expenditure
    data, and measurements affected by a few extreme observations. For raw observations, the exact
    ungrouped median can be calculated even when n is large; grouping is an approximation used when
    data are presented in classes.
    """)

with st.expander("5. Mode: definition and formulae"):
    st.markdown("""
    The **mode** is the most frequently occurring value. For categorical data, it is the category with
    the highest frequency—for example, the most common blood group or exercise level.

    For grouped continuous data, the modal class is the class with the highest frequency. The estimated
    mode is:
    """)
    st.latex(r"\mathrm{Mode}=L+\left(\frac{f_1-f_0}{2f_1-f_0-f_2}\right)h")
    st.markdown("""
    **Meaning of the components**
    - \\(L\\): lower class boundary of the modal class (the class with the highest frequency).
    - \\(f_1\\): frequency of the modal class.
    - \\(f_0\\): frequency of the class immediately preceding the modal class.
    - \\(f_2\\): frequency of the class immediately succeeding the modal class.
    - \\(h\\): width of the modal class (upper boundary − lower boundary).
    - \\(\\mathrm{Mode}\\): estimated mode, interpolated within the modal class using the frequencies of the three adjacent classes.

    The formula assumes a meaningful modal class and uses the frequencies of the preceding and
    succeeding classes to estimate the position of the mode within it. It is intended for grouped
    numerical continuous data, not nominal categories.

    Mode is especially useful when the most common category, product size, dosage form or response is
    more informative than an arithmetic average. A dataset may have more than one mode, or no
    meaningful unique mode.
    """)

# ----------------------------- Data source -------------------------------
st.divider()
st.subheader("Interactive dataset")
st.write("Upload an Excel (.xlsx/.xls) or CSV (.csv) file. The filename can be anything, provided the file contains usable data. If no file is uploaded, the repository teaching workbook is loaded automatically when available.")
uploaded = st.file_uploader("Upload any Excel or CSV file (the filename can be anything)", type=["xlsx", "xls", "csv"], key="lecture3_workbook")
try:
    workbook = load_workbook(uploaded)
except Exception as e:
    st.error(f"Could not read the uploaded file: {e}")
    st.stop()

if workbook is None:
    st.info("Please upload the Excel workbook to begin the practical exercises. For a deployed app, you may alternatively place it at `data/Health_Records_Teaching_Dataset.xlsx` in the GitHub repository.")
    st.stop()

sheet = st.selectbox("Select worksheet", list(workbook.keys()))
data = workbook[sheet].copy()
st.success(f"Loaded {len(data):,} records and {len(data.columns)} columns from **{sheet}**.")
with st.expander("Preview the source data"):
    st.dataframe(data.head(10), use_container_width=True)

numeric_cols = [
    c for c in data.columns
    if pd.api.types.is_numeric_dtype(data[c]) and c.lower() not in ["id"]
]
# Treat every non-numeric, non-date column as categorical.
# This also supports pandas StringDtype columns returned by newer pandas versions.
categorical_cols = [
    c for c in data.columns
    if (
        not pd.api.types.is_numeric_dtype(data[c])
        and not pd.api.types.is_datetime64_any_dtype(data[c])
        and c.lower() not in ["id"]
    )
]

tabs = st.tabs(["Mean", "Median", "Mode"])

# ----------------------------- MEAN -------------------------------------
with tabs[0]:
    st.header("Mean: calculate, check and compare")
    if not numeric_cols:
        st.warning("No numeric variables were found in this worksheet.")
    else:
        variable = st.selectbox("Choose a numerical variable", numeric_cols, key="mean_variable")
        available = data[variable].dropna()
        max_n = len(available)
        n = st.number_input("Number of observations to sample", min_value=2, max_value=max_n, value=min(20, max_n), step=1, key="mean_n")
        sample = sample_column(data, variable, n, numeric=True, state_key="mean_sample")
        st.write(f"Random sample of **{len(sample)}** observations from **{variable}**")
        with st.expander("View sampled observations"):
            st.dataframe(pd.DataFrame({variable: sample}), use_container_width=True)
        mode = st.radio("Choose the data presentation", ["Ungrouped data", "Grouped data"], horizontal=True, key="mean_grouping")
        raw_mean = float(sample.mean())
        if mode == "Ungrouped data":
            st.latex(r"\bar{x}=\frac{\sum x_i}{n}")
            st.write(f"Number of observations, n = {len(sample)}")
            student = st.number_input("Enter your calculated ungrouped mean", value=0.0, format="%.4f", key="mean_ungrouped_answer")
            if st.button("Check ungrouped mean", key="mean_ungrouped_check"):
                st.session_state["mean_ungrouped_checked"] = True
                st.session_state["mean_ungrouped_student"] = student
            if st.session_state.get("mean_ungrouped_checked", False):
                st.write(f"Σx = {sample.sum():.4f}; n = {len(sample)}")
                st.write(f"App calculation: {sample.sum():.4f} / {len(sample)} = **{raw_mean:.4f}**")
                if abs(st.session_state["mean_ungrouped_student"]-raw_mean) <= max(0.02, abs(raw_mean)*0.005):
                    st.success("Correct!")
                else:
                    st.warning("Please review the sum and divide by n. The correct mean is shown above.")
        else:
            st.caption("Choose class limits that cover every sampled observation. The class width determines the intervals.")
            c1, c2, c3 = st.columns(3)
            default_low = float(np.floor(sample.min()))
            default_high = float(np.ceil(sample.max()) + 1)
            lower = c1.number_input("Lower limit", value=default_low, key="mean_lower")
            upper = c2.number_input("Upper limit", value=default_high, key="mean_upper")
            width = c3.number_input("Class width", min_value=0.0001, value=max((default_high-default_low)/5, 0.1), key="mean_width")
            try:
                table = grouped_table(sample, lower, upper, width)
                st.dataframe(table, use_container_width=True)
                st.write(f"Check: Σf = **{int(table['Frequency (f)'].sum())}** (should equal sample size {len(sample)}).")
                method = st.radio("Select the method for grouped mean", ["Direct method", "Assumed mean method", "Step-deviation method"], key="mean_method")
                marks = table["Class mark (x)"].to_numpy()
                assumed = float(marks[len(marks)//2])
                if method != "Direct method":
                    assumed = st.number_input("Assumed mean (A)", value=float(assumed), key="mean_assumed")
                result, details = grouped_mean(table, method, assumed, width)
                student = st.number_input("Enter your grouped mean", value=0.0, format="%.4f", key="mean_grouped_answer")
                if st.button("Check grouped mean", key="mean_grouped_check"):
                    st.session_state["mean_grouped_checked"] = True
                    st.session_state["mean_grouped_student"] = student
                if st.session_state.get("mean_grouped_checked", False):
                    st.write(f"Selected method: **{method}**")
                    if method == "Direct method":
                        st.write(f"Σfx = {details['Σfx']:.4f}; Σf = {details['Σf']:.0f}")
                    elif method == "Assumed mean method":
                        st.write(f"A = {details['A']:.4f}; Σfd = {details['Σfd']:.4f}; Σf = {details['Σf']:.0f}")
                    else:
                        st.write(f"A = {details['A']:.4f}; h = {details['h']:.4f}; Σfu = {details['Σfu']:.4f}; Σf = {details['Σf']:.0f}")
                    st.write(f"App-calculated grouped mean = **{result:.4f}**")
                    if abs(st.session_state["mean_grouped_student"]-result) <= max(0.02, abs(result)*0.005):
                        st.success("Correct!")
                    else:
                        st.warning("Compare your working with the displayed totals and formula.")
                    st.info(f"For comparison, the exact mean of the ungrouped sample is {raw_mean:.4f}. The grouped mean may differ because each class is represented by its midpoint.")
                st.caption("Method selection tip: direct is convenient for small/simple class marks; assumed mean reduces arithmetic with large class marks; step-deviation is especially convenient with equal class widths.")
            except ValueError as e:
                st.error(str(e))

# ----------------------------- MEDIAN -----------------------------------
with tabs[1]:
    st.header("Median: identify the middle observation")
    if not numeric_cols:
        st.warning("No numeric variables were found.")
    else:
        variable = st.selectbox("Choose a numerical variable", numeric_cols, key="median_variable")
        available = data[variable].dropna()
        n = st.number_input("Number of observations to sample", min_value=1, max_value=len(available), value=min(20, len(available)), step=1, key="median_n")
        sample = sample_column(data, variable, n, numeric=True, state_key="median_sample")
        ordered = np.sort(sample.to_numpy(dtype=float))
        st.write(f"Random sample: **{len(sample)}** observations from **{variable}**")
        with st.expander("View sample and ordered values"):
            st.dataframe(pd.DataFrame({"Sample": sample, "Ordered values": pd.Series(ordered)}), use_container_width=True)
        exact_median = float(np.median(ordered))
        st.radio("Choose the median approach", ["Ungrouped observations (exact median)", "Grouped frequency distribution (estimated median)"], key="median_approach", horizontal=False)
        approach = st.session_state["median_approach"]
        if approach.startswith("Ungrouped"):
            if len(ordered) % 2:
                pos = (len(ordered)+1)//2
                st.write(f"Odd n = {len(ordered)}. Median is the {pos}th observation after arranging the data.")
                st.latex(r"\mathrm{Median}=\text{value at position }\frac{n+1}{2}")
            else:
                p1, p2 = len(ordered)//2, len(ordered)//2+1
                st.write(f"Even n = {len(ordered)}. Median is the average of the {p1}th and {p2}th observations.")
                st.latex(r"\mathrm{Median}=\frac{(n/2)^{th}\text{ value}+((n/2)+1)^{th}\text{ value}}{2}")
            student = st.number_input("Enter your median", value=0.0, format="%.4f", key="median_exact_answer")
            if st.button("Check median", key="median_exact_check"):
                st.session_state["median_exact_checked"] = True
                st.session_state["median_exact_student"] = student
            if st.session_state.get("median_exact_checked", False):
                st.write(f"App-calculated median = **{exact_median:.4f}**")
                if abs(st.session_state["median_exact_student"]-exact_median) <= max(0.02, abs(exact_median)*0.005):
                    st.success("Correct!")
                else:
                    st.warning("Check the ordered positions and, for even n, average the two central values.")
        else:
            st.caption("Grouped median is an estimate. It is useful for learning the grouped-data formula or when data are supplied in class intervals.")
            c1, c2, c3 = st.columns(3)
            low = c1.number_input("Lower limit", value=float(np.floor(sample.min())), key="median_lower")
            high = c2.number_input("Upper limit", value=float(np.ceil(sample.max())+1), key="median_upper")
            width = c3.number_input("Class width", min_value=0.0001, value=max((float(np.ceil(sample.max())+1)-float(np.floor(sample.min())))/5, 0.1), key="median_width")
            try:
                table = grouped_table(sample, low, high, width)
                st.dataframe(table, use_container_width=True)
                result, d = grouped_median(table)
                if d is None:
                    st.error("Median class could not be identified. Check the class limits and width.")
                else:
                    st.latex(r"\mathrm{Median}=L+\left(\frac{N/2-cf}{f_m}\right)h")
                    student = st.number_input("Enter grouped median", value=0.0, format="%.4f", key="median_grouped_answer")
                    if st.button("Check grouped median", key="median_grouped_check"):
                        st.session_state["median_grouped_checked"] = True
                        st.session_state["median_grouped_student"] = student
                    if st.session_state.get("median_grouped_checked", False):
                        st.write(f"L={d['L']:.4f}, N={d['N']:.0f}, cf={d['cf']:.0f}, fₘ={d['fm']:.0f}, h={d['h']:.4f}")
                        st.write(f"App-calculated grouped median = **{result:.4f}**")
                        if abs(st.session_state["median_grouped_student"]-result) <= max(0.02, abs(result)*0.005):
                            st.success("Correct!")
                        else:
                            st.warning("Review the median class and substitute the values into the formula.")
                        st.info(f"Exact median from the raw sample = {exact_median:.4f}. The grouped estimate can differ.")
            except ValueError as e:
                st.error(str(e))
        if len(sample) < 30:
            st.info("This is a relatively small sample. The ungrouped median is straightforward and retains the exact observed value. Grouping is still possible for practising the grouped formula.")
        else:
            st.info("With this larger sample, grouping can make a frequency distribution easier to present. However, the exact median can still be calculated from the raw observations; sample size alone does not make grouping compulsory.")

# ----------------------------- MODE -------------------------------------
with tabs[2]:
    st.header("Mode: find the most frequent value or category")
    mode_type = st.radio("Choose the type of variable", ["Categorical variable", "Numerical variable"], horizontal=True, key="mode_type")
    options = categorical_cols if mode_type == "Categorical variable" else numeric_cols
    if not options:
        st.warning("No suitable columns of this type were found.")
    else:
        variable = st.selectbox("Choose a variable", options, key="mode_variable")
        available = data[variable].dropna()
        n = st.number_input("Number of observations to sample", min_value=1, max_value=len(available), value=min(30, len(available)), step=1, key="mode_n")
        sample = sample_column(data, variable, n, numeric=(mode_type == "Numerical variable"), state_key="mode_sample")
        freq = sample.value_counts(dropna=True)
        max_freq = int(freq.max())
        modes = freq[freq == max_freq].index.tolist()
        st.write(f"Random sample: **{len(sample)}** observations from **{variable}**")
        with st.expander("View sampled observations"):
            st.dataframe(pd.DataFrame({variable: sample}), use_container_width=True)
        st.subheader("Frequency distribution")
        freq_table = freq.rename_axis("Value/category").reset_index(name="Frequency")
        st.dataframe(freq_table, use_container_width=True)
        if mode_type == "Categorical variable":
            st.markdown("For a categorical variable, use the category with the greatest frequency. Do not calculate a numerical average of category labels.")
            st.write("App-calculated mode:", ", ".join(map(str, modes)), f"(frequency = {max_freq})")
            student_mode = st.text_input("Enter the modal category exactly as shown in the table", key="mode_category_answer")
            if st.button("Check modal category", key="mode_category_check"):
                st.session_state["mode_category_checked"] = True
                st.session_state["mode_category_student"] = student_mode.strip()
            if st.session_state.get("mode_category_checked", False):
                if st.session_state["mode_category_student"].casefold() in [str(x).casefold() for x in modes]:
                    st.success("Correct!")
                else:
                    st.warning(f"The modal category/categories are: {', '.join(map(str, modes))}.")
        else:
            st.radio("Choose the mode method", ["Ungrouped data (frequency method)", "Grouped data (modal class formula)"], key="mode_approach")
            approach = st.session_state["mode_approach"]
            if approach.startswith("Ungrouped"):
                st.write("App-calculated mode:", ", ".join(f"{float(x):g}" for x in modes), f"(frequency = {max_freq})")
                student_mode = st.number_input("Enter one modal value", value=0.0, format="%.4f", key="mode_numeric_answer")
                if st.button("Check mode", key="mode_numeric_check"):
                    st.session_state["mode_numeric_checked"] = True
                    st.session_state["mode_numeric_student"] = student_mode
                if st.session_state.get("mode_numeric_checked", False):
                    if any(abs(float(st.session_state["mode_numeric_student"])-float(x)) < 1e-8 for x in modes):
                        st.success("Correct!")
                    else:
                        st.warning("The mode is the observed value with the greatest frequency. The table shows the correct value(s).")
            else:
                st.caption("The grouped modal-class formula is intended for numerical continuous data grouped into class intervals.")
                c1, c2, c3 = st.columns(3)
                low = c1.number_input("Lower limit", value=float(np.floor(sample.min())), key="mode_lower")
                high = c2.number_input("Upper limit", value=float(np.ceil(sample.max())+1), key="mode_upper")
                width = c3.number_input("Class width", min_value=0.0001, value=max((float(np.ceil(sample.max())+1)-float(np.floor(sample.min())))/5, 0.1), key="mode_width")
                try:
                    table = grouped_table(sample, low, high, width)
                    st.dataframe(table, use_container_width=True)
                    result, d, modal_idx = grouped_mode(table)
                    if d is None:
                        st.warning("The modal class is at an edge, there are too few classes, or the interpolation denominator is zero. Adjust the class limits or class width.")
                    else:
                        st.latex(r"\mathrm{Mode}=L+\left(\frac{f_1-f_0}{2f_1-f_0-f_2}\right)h")
                        student = st.number_input("Enter grouped mode", value=0.0, format="%.4f", key="mode_grouped_answer")
                        if st.button("Check grouped mode", key="mode_grouped_check"):
                            st.session_state["mode_grouped_checked"] = True
                            st.session_state["mode_grouped_student"] = student
                        if st.session_state.get("mode_grouped_checked", False):
                            st.write(f"Modal class: **{table.iloc[modal_idx]['Class interval']}**")
                            st.write(f"L={d['L']:.4f}, f₁={d['f1']:.0f}, f₀={d['f0']:.0f}, f₂={d['f2']:.0f}, h={d['h']:.4f}")
                            st.write(f"App-calculated grouped mode = **{result:.4f}**")
                            if abs(st.session_state["mode_grouped_student"]-result) <= max(0.02, abs(result)*0.005):
                                st.success("Correct!")
                            else:
                                st.warning("Review the modal class and its preceding and succeeding frequencies.")
                except ValueError as e:
                    st.error(str(e))

st.divider()
st.markdown("""
### Key learning points
1. Mean uses every numerical observation but is affected by extreme values.
2. Median depends on the ordered position of observations and is resistant to extreme values.
3. Mode identifies the most frequent value or category and can be used with nominal data.
4. Grouping continuous observations makes calculations and presentation more compact, but grouped measures are generally estimates.
""")
