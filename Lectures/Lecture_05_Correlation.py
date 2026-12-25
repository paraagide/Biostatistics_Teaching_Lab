from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

st.set_page_config(page_title="Lecture 5 – Correlation", page_icon="🔗", layout="wide")

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "data" / "Health_Records_Teaching_Dataset.xlsx"

st.title("Lecture 5 – Correlation")
st.caption("BP801T – Biostatistics and Research Methodology")
st.markdown("""
**Learning outcomes**

By the end of this lecture, students should be able to:
1. Explain positive, negative and zero correlation.
2. Explore relationships between two quantitative variables using a scatter plot.
3. Calculate and interpret covariance and explain its limitation.
4. Standardise observations as Z-scores and calculate Pearson's correlation coefficient.
5. Derive the computational formula for Pearson's correlation coefficient from the Z-score formula.
6. Explain geometrically why Pearson's correlation coefficient is the cosine of the angle between two centred data vectors.
""")

def load_data():
    if DATA_PATH.exists():
        try:
            return pd.read_excel(DATA_PATH)
        except Exception as exc:
            st.error(f"Could not read the repository dataset: {exc}")
    return None

def read_uploaded_file(uploaded):
    if uploaded is None:
        return None
    try:
        if uploaded.name.lower().endswith(".csv"):
            return pd.read_csv(uploaded)
        return pd.read_excel(uploaded)
    except Exception as exc:
        st.error(f"Could not read the uploaded file: {exc}")
        return None

def numeric_columns(df):
    return df.select_dtypes(include=np.number).columns.tolist()

def sample_data(df, key, n):
    if key not in st.session_state or st.session_state.get(key + "_n") != n:
        st.session_state[key] = df.sample(n=n, random_state=None).reset_index(drop=True)
        st.session_state[key + "_n"] = n
    return st.session_state[key]

tabs = st.tabs([
    "1. Meaning of correlation",
    "2. Explore the dataset",
    "3. Covariance laboratory",
    "4. Z-scores and derivation",
    "5. Correlation as an angle"
])

with tabs[0]:
    st.header("What is correlation?")
    st.write("""
Correlation describes the **direction and strength of association** between two variables.
It helps us examine whether changes in one variable tend to accompany changes in another.
Correlation does not, by itself, establish a cause-and-effect relationship.
""")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### Positive correlation")
        st.write("Higher values of X tend to occur with higher values of Y.")
        fig, ax = plt.subplots()
        ax.scatter([1, 2, 3, 4, 5], [1.2, 2.1, 2.7, 4.2, 4.8])
        ax.set(xlabel="X", ylabel="Y", title="Positive association")
        st.pyplot(fig)
        plt.close(fig)
    with c2:
        st.markdown("#### Negative correlation")
        st.write("Higher values of X tend to occur with lower values of Y.")
        fig, ax = plt.subplots()
        ax.scatter([1, 2, 3, 4, 5], [5, 4.1, 3.2, 2.1, 1.2])
        ax.set(xlabel="X", ylabel="Y", title="Negative association")
        st.pyplot(fig)
        plt.close(fig)
    with c3:
        st.markdown("#### Weak/no linear correlation")
        st.write("There is no clear straight-line pattern.")
        fig, ax = plt.subplots()
        ax.scatter([1, 2, 3, 4, 5, 6], [3, 1, 4, 2, 5, 3.5])
        ax.set(xlabel="X", ylabel="Y", title="Weak linear association")
        st.pyplot(fig)
        plt.close(fig)
    st.info("Pearson's r measures the strength and direction of a linear relationship. A curved relationship may exist even when Pearson's r is near zero.")

with tabs[1]:
    st.header("Explore relationships in the teaching dataset")
    uploaded = st.file_uploader("Optionally upload an Excel or CSV dataset", type=["xlsx", "xls", "csv"], key="corr_upload")
    df = read_uploaded_file(uploaded) if uploaded else load_data()
    if df is None:
        st.warning("Place Health_Records_Teaching_Dataset.xlsx in the repository's data folder, or upload a dataset above.")
    else:
        cols = numeric_columns(df)
        if len(cols) < 2:
            st.error("The selected dataset must contain at least two numeric columns.")
        else:
            st.write(f"Dataset contains **{len(df):,} records** and **{len(df.columns)} columns**.")
            xcol = st.selectbox("Select X variable", cols, index=0, key="corr_xcol")
            y_options = [c for c in cols if c != xcol]
            ycol = st.selectbox("Select Y variable", y_options, index=0, key="corr_ycol")
            max_n = len(df)
            n = st.slider("Number of observations in the sample", min_value=3, max_value=max_n, value=min(30, max_n), key="corr_n")
            if st.button("Generate / refresh random sample", key="corr_refresh"):
                st.session_state.pop("corr_sample", None)
            sample = sample_data(df[[xcol, ycol]].dropna(), "corr_sample", min(n, len(df[[xcol, ycol]].dropna())))
            st.dataframe(sample, use_container_width=True)
            if len(sample) >= 3:
                r = sample[xcol].corr(sample[ycol])
                cov = sample[xcol].cov(sample[ycol])
                fig, ax = plt.subplots()
                ax.scatter(sample[xcol], sample[ycol])
                ax.set(xlabel=xcol, ylabel=ycol, title=f"Scatter plot: {xcol} vs {ycol}")
                st.pyplot(fig)
                plt.close(fig)
                a, b = st.columns(2)
                a.metric("Sample covariance", f"{cov:.5g}")
                b.metric("Pearson correlation (r)", f"{r:.4f}")
                st.write("Interpret r by its sign (direction) and absolute magnitude (strength). The interpretation also depends on context and the scatter plot.")
            st.caption("The sample remains unchanged when you interact with other controls. Use the refresh button to draw a new random sample.")

with tabs[2]:
    st.header("Covariance laboratory")
    st.markdown("### 1. Recall how we calculate variance")
    st.write(
        "For one variable X, we first find how far each observation is from the mean. "
        "What do we do with each deviation? We square it, so that negative and positive "
        "deviations do not cancel and larger departures contribute more."
    )
    st.latex(r"d_{x_i}=x_i-\bar{x}\qquad\qquad s_x^2=\frac{\sum d_{x_i}^2}{n-1}")
    st.write("Change the three observations below. Watch the deviations add to zero, then see the squared deviations and sample variance.")
    variance_input = pd.DataFrame({"X": [2.0, 4.0, 6.0]})
    variance_data = st.data_editor(
        variance_input, num_rows="fixed", use_container_width=True,
        column_config={"X": st.column_config.NumberColumn("X", step=0.01, format="%.2f")},
        key="cov_variance_three_values_v2"
    )
    vx = pd.to_numeric(variance_data["X"], errors="coerce").to_numpy(dtype=float)
    if len(vx) == 3 and np.isfinite(vx).all():
        vxbar = float(vx.mean())
        vdx = vx - vxbar
        variance_table = pd.DataFrame({
            "X": vx, "Deviation (X − X̄)": vdx,
            "Squared deviation": vdx ** 2
        })
        st.dataframe(variance_table.style.format("{:.4f}"), use_container_width=True, hide_index=True)
        v1, v2, v3 = st.columns(3)
        v1.metric("Sum of deviations", f"{vdx.sum():.6f}")
        v2.metric("Sum of squared deviations", f"{np.sum(vdx**2):.6f}")
        v3.metric("Sample variance (÷ n − 1)", f"{np.sum(vdx**2)/2:.6f}")
        st.caption("The deviations sum to zero (apart from rounding). We therefore use the sum of the individually squared deviations, divided by n − 1.")
    else:
        st.warning("Enter three finite numeric X values.")

    st.divider()
    st.markdown("### 2. Extend the same idea to paired X and Y observations")
    st.write(
        "For covariance, retain the pairing. For each row, multiply the deviation of X "
        "from its mean by the deviation of its paired Y from its mean. Same-direction "
        "deviations give a positive product; opposite-direction deviations give a negative product."
    )
    st.latex(r"s_{xy}=\frac{\sum (x_i-\bar{x})(y_i-\bar{y})}{n-1}")
    st.write("Edit the paired observations. The table calculates both sets of squared deviations as well as the paired cross-product.")
    pair_default = pd.DataFrame({"X": [1.0, 2.0, 3.0], "Y": [2.0, 4.0, 5.0]})
    pair_data = st.data_editor(
        pair_default, num_rows="dynamic", use_container_width=True,
        column_config={
            "X": st.column_config.NumberColumn("X", step=0.01, format="%.2f"),
            "Y": st.column_config.NumberColumn("Y", step=0.01, format="%.2f")
        }, key="cov_paired_values_v2"
    )
    px = pd.to_numeric(pair_data["X"], errors="coerce").to_numpy(dtype=float)
    py = pd.to_numeric(pair_data["Y"], errors="coerce").to_numpy(dtype=float)
    valid_pair = np.isfinite(px) & np.isfinite(py)
    px, py = px[valid_pair], py[valid_pair]
    if len(px) >= 2 and np.var(px, ddof=1) > 0 and np.var(py, ddof=1) > 0:
        xbar, ybar = px.mean(), py.mean()
        dx, dy = px - xbar, py - ybar
        cross = dx * dy
        cov_table = pd.DataFrame({
            "X": px, "Y": py, "dₓ = X − X̄": dx, "dᵧ = Y − Ȳ": dy,
            "dₓ²": dx**2, "dᵧ²": dy**2, "dₓdᵧ": cross
        })
        st.dataframe(cov_table.style.format("{:.4f}"), use_container_width=True, hide_index=True)
        cov = float(cross.sum() / (len(px) - 1))
        r_pair = float(np.corrcoef(px, py)[0, 1])
        totals = pd.DataFrame([{
            "Σdₓ²": (dx**2).sum(), "Σdᵧ²": (dy**2).sum(),
            "Σdₓdᵧ": cross.sum(), "Covariance = Σdₓdᵧ/(n−1)": cov
        }])
        st.dataframe(totals.style.format("{:.5f}"), use_container_width=True, hide_index=True)
        st.metric("Pearson correlation for these pairs", f"{r_pair:.5f}")
        st.caption("The covariance uses the SUM OF THE PAIRED PRODUCTS dₓdᵧ, not the sum of their squares. The squared-deviation columns are shown to connect covariance with the variance calculation and later standardisation.")

        st.markdown("### 3. Change the units: covariance changes, relationship does not")
        st.write("Choose conversion multipliers. For example, multiplying X by 100 converts a measurement to a unit one-hundredth as large; multiplying Y by 1000 similarly changes its numerical scale. The point pattern and Pearson r are unchanged by positive unit conversions, but covariance is multiplied by both conversion factors.")
        u1, u2 = st.columns(2)
        with u1:
            scale_x = st.number_input("Multiplier applied to X", min_value=0.000001, value=100.0, step=1.0, format="%.6f", key="cov_scale_x_v2")
        with u2:
            scale_y = st.number_input("Multiplier applied to Y", min_value=0.000001, value=0.001, step=0.001, format="%.6f", key="cov_scale_y_v2")
        cov_converted = float(np.cov(px * scale_x, py * scale_y, ddof=1)[0, 1])
        cc1, cc2, cc3 = st.columns(3)
        cc1.metric("Original covariance", f"{cov:.6g}")
        cc2.metric("Covariance after unit conversion", f"{cov_converted:.6g}")
        cc3.metric("Pearson r (unchanged)", f"{r_pair:.5f}")
        st.info("A large numerical covariance does not necessarily mean a strong relationship. Its magnitude depends on the units of both variables. Correlation removes these units by standardising both variables.")
    else:
        st.warning("Enter at least two complete paired observations, with variation in both X and Y.")

with tabs[3]:
    st.header("From unit-dependent covariance to unit-free correlation")
    st.markdown("### 1. Start with the problem: changing units changes covariance")
    st.write(
        "Enter the same paired observations in two different unit systems. For example, "
        "X might be recorded in grams in the first table and milligrams in the second; "
        "Y might be recorded in milligrams and micrograms. Use equivalent values in each row."
    )
    base = pd.DataFrame({"X (unit A)": [1.0, 2.0, 3.0, 4.0], "Y (unit A)": [2.0, 3.0, 5.0, 4.0]})
    converted = pd.DataFrame({"X (unit B)": [1000.0, 2000.0, 3000.0, 4000.0], "Y (unit B)": [2000.0, 3000.0, 5000.0, 4000.0]})
    left, right = st.columns(2)
    with left:
        st.markdown("**Table A – first unit system**")
        unit_a = st.data_editor(base, num_rows="dynamic", use_container_width=True, key="z_unit_a_editor_v2", column_config={
            "X (unit A)": st.column_config.NumberColumn(step=0.01, format="%.2f"),
            "Y (unit A)": st.column_config.NumberColumn(step=0.01, format="%.2f")})
    with right:
        st.markdown("**Table B – second unit system**")
        unit_b = st.data_editor(converted, num_rows="dynamic", use_container_width=True, key="z_unit_b_editor_v2", column_config={
            "X (unit B)": st.column_config.NumberColumn(step=0.01, format="%.2f"),
            "Y (unit B)": st.column_config.NumberColumn(step=0.01, format="%.2f")})

    axv = pd.to_numeric(unit_a.iloc[:, 0], errors="coerce").to_numpy(dtype=float)
    ayv = pd.to_numeric(unit_a.iloc[:, 1], errors="coerce").to_numpy(dtype=float)
    bxv = pd.to_numeric(unit_b.iloc[:, 0], errors="coerce").to_numpy(dtype=float)
    byv = pd.to_numeric(unit_b.iloc[:, 1], errors="coerce").to_numpy(dtype=float)
    va = np.isfinite(axv) & np.isfinite(ayv)
    vb = np.isfinite(bxv) & np.isfinite(byv)
    axv, ayv, bxv, byv = axv[va], ayv[va], bxv[vb], byv[vb]
    valid_lengths = len(axv) >= 3 and len(bxv) == len(axv) and len(byv) == len(axv)
    if valid_lengths and all(np.std(z, ddof=1) > 0 for z in [axv, ayv, bxv, byv]):
        cov_a = float(np.cov(axv, ayv, ddof=1)[0, 1])
        cov_b = float(np.cov(bxv, byv, ddof=1)[0, 1])
        ra = float(np.corrcoef(axv, ayv)[0, 1])
        rb = float(np.corrcoef(bxv, byv)[0, 1])
        ca, cb, cr = st.columns(3)
        ca.metric("Covariance – Table A", f"{cov_a:.6g}")
        cb.metric("Covariance – Table B", f"{cov_b:.6g}")
        cr.metric("Correlation r (A / B)", f"{ra:.5f} / {rb:.5f}")
        if not np.isclose(ra, rb, atol=1e-6):
            st.warning("The two tables do not currently describe exactly the same linear relationship. Check that Table B contains equivalent, consistently converted paired observations. The correlation values will therefore differ.")
        else:
            st.success("The covariance values differ because the units differ, while Pearson's r remains the same.")

        st.markdown("### 2. Request standard deviations and standardise each variable")
        st.write("Click the button to calculate the sample standard deviations and reveal the Z-score columns. Each observation is now expressed as its distance from the mean in standard-deviation units.")
        if st.button("Calculate standard deviations and reveal Z-scores", key="show_zscore_unit_tables_v2"):
            st.session_state["show_zscore_unit_tables_v2_done"] = True
        if st.session_state.get("show_zscore_unit_tables_v2_done", False):
            sxa, sya = float(np.std(axv, ddof=1)), float(np.std(ayv, ddof=1))
            sxb, syb = float(np.std(bxv, ddof=1)), float(np.std(byv, ddof=1))
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("SD of X – A", f"{sxa:.5f}")
            m2.metric("SD of Y – A", f"{sya:.5f}")
            m3.metric("SD of X – B", f"{sxb:.5f}")
            m4.metric("SD of Y – B", f"{syb:.5f}")
            zxa, zya = (axv-axv.mean())/sxa, (ayv-ayv.mean())/sya
            zxb, zyb = (bxv-bxv.mean())/sxb, (byv-byv.mean())/syb
            za_table = pd.DataFrame({"X (A)": axv, "Y (A)": ayv, "zₓ": zxa, "zᵧ": zya, "zₓzᵧ": zxa*zya})
            zb_table = pd.DataFrame({"X (B)": bxv, "Y (B)": byv, "zₓ": zxb, "zᵧ": zyb, "zₓzᵧ": zxb*zyb})
            zl, zr = st.columns(2)
            with zl:
                st.markdown("**Standardised Table A**")
                st.dataframe(za_table.style.format("{:.5f}"), use_container_width=True, hide_index=True)
                st.metric("Σ(zₓzᵧ) for A", f"{np.sum(zxa*zya):.6f}")
                st.metric("r for A = Σ(zₓzᵧ)/(n−1)", f"{np.sum(zxa*zya)/(len(zxa)-1):.6f}")
            with zr:
                st.markdown("**Standardised Table B**")
                st.dataframe(zb_table.style.format("{:.5f}"), use_container_width=True, hide_index=True)
                st.metric("Σ(zₓzᵧ) for B", f"{np.sum(zxb*zyb):.6f}")
                st.metric("r for B = Σ(zₓzᵧ)/(n−1)", f"{np.sum(zxb*zyb)/(len(zxb)-1):.6f}")
            st.success("After standardisation, both unit systems give the same Pearson correlation (provided the paired observations represent the same data under a consistent positive linear unit conversion).")
    else:
        st.warning("Enter at least three complete paired observations in both tables. Each table must have the same number of valid rows and variation in both variables.")

    st.divider()
    st.header("Deriving the computational formula for Pearson's r")
    st.write("Now that we have seen why standardisation removes the units, we can derive the familiar computational formula from the Z-score definition.")
    st.subheader("Step 1 – Standardise the observations")
    st.latex(r"z_{x_i}=\frac{x_i-\bar{x}}{s_x}\qquad\qquad z_{y_i}=\frac{y_i-\bar{y}}{s_y}")
    st.write("Here, sₓ and sᵧ are the sample standard deviations.")
    st.subheader("Step 2 – Write correlation in terms of Z-scores")
    st.latex(r"\boxed{r=\frac{1}{n-1}\sum_{i=1}^{n}z_{x_i}z_{y_i}}")
    st.write("Substitute the expressions for the two Z-scores:")
    st.latex(r"r=\frac{1}{n-1}\sum_{i=1}^{n}\left(\frac{x_i-\bar{x}}{s_x}\right)\left(\frac{y_i-\bar{y}}{s_y}\right)")
    st.write("Since sₓ and sᵧ are constants for the sample, take them outside the summation:")
    st.latex(r"r=\frac{1}{(n-1)s_xs_y}\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})")
    st.subheader("Step 3 – Substitute the standard deviation formulae")
    st.latex(r"s_x=\sqrt{\frac{\sum_{i=1}^{n}(x_i-\bar{x})^2}{n-1}}\qquad s_y=\sqrt{\frac{\sum_{i=1}^{n}(y_i-\bar{y})^2}{n-1}}")
    st.latex(r"(n-1)s_xs_y=\sqrt{\left[\sum_{i=1}^{n}(x_i-\bar{x})^2\right]\left[\sum_{i=1}^{n}(y_i-\bar{y})^2\right]}")
    st.latex(r"\boxed{r=\frac{\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})}{\sqrt{\left[\sum_{i=1}^{n}(x_i-\bar{x})^2\right]\left[\sum_{i=1}^{n}(y_i-\bar{y})^2\right]}}}")
    st.subheader("Step 4 – Express the deviations using raw totals")
    st.latex(r"\sum(x_i-\bar{x})(y_i-\bar{y})=\sum x_iy_i-\frac{(\sum x_i)(\sum y_i)}{n}")
    st.latex(r"\sum(x_i-\bar{x})^2=\sum x_i^2-\frac{(\sum x_i)^2}{n}\qquad\sum(y_i-\bar{y})^2=\sum y_i^2-\frac{(\sum y_i)^2}{n}")
    st.subheader("Step 5 – The computational formula")
    st.latex(r"\boxed{r=\frac{n\sum x_iy_i-(\sum x_i)(\sum y_i)}{\sqrt{[n\sum x_i^2-(\sum x_i)^2][n\sum y_i^2-(\sum y_i)^2]}}}")
    st.success("This is the computational formula for Pearson's correlation coefficient. It is derived directly from the Z-score definition.")

    st.subheader("Verify the derivation with your own dataset")
    st.write("Edit the paired observations. Both methods should give the same value of r.")
    example = pd.DataFrame({"X": [2.0, 4.0, 5.0, 7.0], "Y": [1.0, 3.0, 4.0, 8.0]})
    dat = st.data_editor(example, num_rows="dynamic", key="derive_editor", use_container_width=True)
    try:
        x = pd.to_numeric(dat["X"], errors="coerce").to_numpy(dtype=float)
        y = pd.to_numeric(dat["Y"], errors="coerce").to_numpy(dtype=float)
        valid = np.isfinite(x) & np.isfinite(y)
        x, y = x[valid], y[valid]
        if len(x) >= 3 and np.std(x, ddof=1) > 0 and np.std(y, ddof=1) > 0:
            zx = (x - x.mean()) / x.std(ddof=1)
            zy = (y - y.mean()) / y.std(ddof=1)
            r_z = np.sum(zx * zy) / (len(x) - 1)
            n = len(x)
            numerator = n * np.sum(x * y) - np.sum(x) * np.sum(y)
            denominator = np.sqrt((n * np.sum(x * x) - np.sum(x) ** 2) * (n * np.sum(y * y) - np.sum(y) ** 2))
            r_raw = numerator / denominator
            col1, col2 = st.columns(2)
            col1.metric("Using Z-scores", f"{r_z:.6f}")
            col2.metric("Using computational formula", f"{r_raw:.6f}")
            st.caption(f"Absolute difference: {abs(r_z-r_raw):.3e}")
        else:
            st.info("Enter at least three valid paired observations, with variation in both variables.")
    except Exception:
        st.warning("Please enter numeric paired observations.")

with tabs[4]:
    st.header("Correlation as the cosine of an angle")
    st.write("For three observations, construct the centred deviation vectors:")
    st.latex(
        r"\mathbf{x}=\begin{bmatrix}"
        r"x_1-\bar{x}\\x_2-\bar{x}\\x_3-\bar{x}"
        r"\end{bmatrix}"
        r"\qquad"
        r"\mathbf{y}=\begin{bmatrix}"
        r"y_1-\bar{y}\\y_2-\bar{y}\\y_3-\bar{y}"
        r"\end{bmatrix}"
    )
    st.write(
        "The three coordinates represent the three observations. They are the coordinates "
        "of vectors in a three-dimensional mathematical space."
    )
    st.write("Pearson's correlation coefficient is the normalised dot product:")
    st.latex(
        r"r=\frac{\mathbf{x}\cdot\mathbf{y}}"
        r"{\|\mathbf{x}\|\,\|\mathbf{y}\|}"
        r"=\cos\theta"
    )

    st.markdown("### Why is the dot product related to the cosine of the angle?")
    st.write(
        "In this section, x and y denote the centred data vectors. Their coordinates "
        "are the paired deviations from the respective means."
    )

    st.markdown("**Step 1 — The dot product is the sum of paired component products**")
    st.write(
        "Multiply corresponding coordinates of the two vectors and add the products. "
        "The components are signed values, not absolute magnitudes:"
    )
    st.latex(
        r"\mathbf{x}\cdot\mathbf{y}"
        r"=x_1y_1+x_2y_2+x_3y_3"
        r"=\sum_{i=1}^{3}x_iy_i"
    )
    st.write("For centred observations, this becomes:")
    st.latex(
        r"\mathbf{x}\cdot\mathbf{y}"
        r"=\sum_{i=1}^{3}(x_i-\bar{x})(y_i-\bar{y})"
    )

    st.markdown("**Step 2 — The geometric expression for the dot product**")
    st.write(
        "The dot product can also be expressed as the product of the lengths "
        "(magnitudes) of the two vectors and the cosine of the angle between them:"
    )
    st.latex(
        r"\boxed{\mathbf{x}\cdot\mathbf{y}"
        r"=\|\mathbf{x}\|\,\|\mathbf{y}\|\cos\theta}"
    )
    st.write("The magnitudes of the centred data vectors are:")
    st.latex(
        r"\|\mathbf{x}\|="
        r"\sqrt{\sum_{i=1}^{3}x_i^2}"
        r"\qquad"
        r"\|\mathbf{y}\|="
        r"\sqrt{\sum_{i=1}^{3}y_i^2}"
    )

    st.markdown("**How does this relate to the projection of Y onto X?**")
    st.write(
        "The scalar projection (signed component) of Y along X is the dot product "
        "divided by the length of X. Multiplying this scalar by the unit direction "
        "of X gives the vector projection:"
    )
    st.latex(
        r"\operatorname{comp}_{\mathbf{x}}\mathbf{y}"
        r"=\frac{\mathbf{x}\cdot\mathbf{y}}{\|\mathbf{x}\|}"
    )
    st.latex(
        r"\operatorname{proj}_{\mathbf{x}}\mathbf{y}"
        r"=\frac{\mathbf{x}\cdot\mathbf{y}}{\|\mathbf{x}\|^2}\,\mathbf{x}"
    )
    st.write(
        "The dot product therefore determines both the size and direction of the "
        "projection. If the angle is obtuse, the dot product is negative and the "
        "projection points opposite to X."
    )

    st.markdown("**Step 3 — Equate the two expressions**")
    st.write(
        "Since both expressions represent the same dot product, the sum of the "
        "paired component products equals the product of the vector magnitudes "
        "multiplied by cos θ:"
    )
    st.latex(
        r"\sum_{i=1}^{3}x_iy_i"
        r"=\|\mathbf{x}\|\,\|\mathbf{y}\|\cos\theta"
    )

    st.markdown("**Step 4 — Make cos θ the subject**")
    st.write("Divide both sides by the product of the two vector magnitudes:")
    st.latex(
        r"\boxed{\cos\theta="
        r"\frac{\displaystyle\sum_{i=1}^{3}x_iy_i}"
        r"{\|\mathbf{x}\|\,\|\mathbf{y}\|}}"
    )
    st.write("Substitute the expressions for the vector magnitudes:")
    st.latex(
        r"\cos\theta="
        r"\frac{\displaystyle\sum_{i=1}^{3}x_iy_i}"
        r"{\sqrt{\displaystyle\sum_{i=1}^{3}x_i^2}"
        r"\;\sqrt{\displaystyle\sum_{i=1}^{3}y_i^2}}"
    )

    st.markdown("**Step 5 — Compare with Pearson's correlation formula**")
    st.write(
        "Recall that xᵢ and yᵢ in the following expression represent the centred "
        "deviations (Xᵢ − X̄) and (Yᵢ − Ȳ). Pearson's deviation-based formula is:"
    )
    st.latex(
        r"r="
        r"\frac{\displaystyle\sum_{i=1}^{n}"
        r"(X_i-\bar{X})(Y_i-\bar{Y})}"
        r"{\sqrt{\displaystyle\sum_{i=1}^{n}(X_i-\bar{X})^2}"
        r"\;\sqrt{\displaystyle\sum_{i=1}^{n}(Y_i-\bar{Y})^2}}"
    )
    st.write(
        "Its numerator is the dot product of the centred vectors. Its denominator "
        "is the product of their magnitudes. Thus, the numerator and denominator "
        "are exactly the same as those in the expression for cos θ."
    )
    st.latex(
        r"\boxed{"
        r"r="
        r"\frac{\mathbf{x}\cdot\mathbf{y}}"
        r"{\|\mathbf{x}\|\,\|\mathbf{y}\|}"
        r"=\cos\theta}"
    )
    st.success(
        "Therefore, Pearson's correlation coefficient is the cosine of the angle "
        "between the two centred data vectors. This result applies to any number "
        "of paired observations; the three-dimensional diagram is an illustration using n = 3."
    )

    st.write("Enter three observations for each variable. Use the controls below to reveal each coordinate component and then construct the vectors.")
    left, right = st.columns(2)
    with left:
        xv = st.text_input("Three X observations (comma-separated)", "2, 4, 6", key="vec_x")
    with right:
        yv = st.text_input("Three Y observations (comma-separated)", "3, 6, 5", key="vec_y")

    try:
        xraw = np.array([float(v.strip()) for v in xv.split(",")])
        yraw = np.array([float(v.strip()) for v in yv.split(",")])
        if len(xraw) != 3 or len(yraw) != 3:
            st.error("Enter exactly three values for X and three for Y.")
        else:
            a = xraw - xraw.mean()
            b = yraw - yraw.mean()
            na, nb = np.linalg.norm(a), np.linalg.norm(b)
            if na == 0 or nb == 0:
                st.error("Each variable must have some variation.")
            else:
                dot = float(np.dot(a, b))
                r = dot / (na * nb)
                theta = float(np.degrees(np.arccos(np.clip(r, -1, 1))))
                projection = (dot / (na**2)) * a
                residual = b - projection

                st.write("Centred X vector:")
                st.latex(
                    r"\mathbf{x}=\begin{bmatrix}" +
                    r"\ ".join([f"{v:.4f}" for v in a]) +
                    r"\end{bmatrix}"
                )
                st.write("Centred Y vector:")
                st.latex(
                    r"\mathbf{y}=\begin{bmatrix}" +
                    r"\ ".join([f"{v:.4f}" for v in b]) +
                    r"\end{bmatrix}"
                )
                col1, col2, col3 = st.columns(3)
                col1.metric("Angle θ", f"{theta:.2f}°")
                col2.metric("Pearson r", f"{r:.4f}")
                col3.metric("Dot product", f"{dot:.4f}")
                if abs(abs(r) - 1.0) < 1e-8:
                    st.info(
                        "Here the centred vectors are collinear (r = +1 or −1). "
                        "The projection therefore lies on the same line as the original vectors, "
                        "so some arrows necessarily overlap. Try a different Y dataset to separate them."
                    )
                st.write("Projection of Y onto X:")
                st.latex(
                    r"\operatorname{proj}_{\mathbf{x}}\mathbf{y}=" +
                    r"\begin{bmatrix}" +
                    r"\ ".join([f"{v:.4f}" for v in projection]) +
                    r"\end{bmatrix}"
                )

                # Progressive construction: reveal each coordinate component,
                # then the resultant vector, first for X and then for Y.
                st.markdown("#### Build the vectors one coordinate at a time")
                st.write(
                    "Reveal the three centred coordinates in sequence. Each coordinate is "
                    "shown as a component parallel to one of the three axes. Then reveal the "
                    "resultant vector from the common origin."
                )

                stage_defaults = {
                    "corr_x_components": 0,
                    "corr_x_resultant": False,
                    "corr_y_components": 0,
                    "corr_y_resultant": False,
                    "corr_show_projection": False,
                }
                for state_key, default_value in stage_defaults.items():
                    if state_key not in st.session_state:
                        st.session_state[state_key] = default_value

                # X construction controls
                st.markdown("**Part A — Construct the centred X vector**")
                xcols = st.columns(5)
                x_actions = [
                    ("1. Reveal x₁", 1),
                    ("2. Reveal x₂", 2),
                    ("3. Reveal x₃", 3),
                ]
                for col, (label, stage) in zip(xcols[:3], x_actions):
                    with col:
                        if st.button(label, key=f"reveal_x_component_{stage}"):
                            st.session_state.corr_x_components = stage
                with xcols[3]:
                    if st.button("4. Draw X vector", key="draw_x_resultant"):
                        st.session_state.corr_x_resultant = True
                with xcols[4]:
                    if st.button("Reset all", key="reset_all_vector_stages"):
                        for state_key, default_value in stage_defaults.items():
                            st.session_state[state_key] = default_value

                # Y construction controls
                st.markdown("**Part B — Construct the centred Y vector**")
                ycols = st.columns(5)
                y_actions = [
                    ("5. Reveal y₁", 1),
                    ("6. Reveal y₂", 2),
                    ("7. Reveal y₃", 3),
                ]
                for col, (label, stage) in zip(ycols[:3], y_actions):
                    with col:
                        if st.button(label, key=f"reveal_y_component_{stage}"):
                            st.session_state.corr_y_components = stage
                with ycols[3]:
                    if st.button("8. Draw Y vector", key="draw_y_resultant"):
                        st.session_state.corr_y_resultant = True
                with ycols[4]:
                    if st.button("9. Show projection", key="reveal_projection"):
                        st.session_state.corr_show_projection = True

                fig = go.Figure()

                # Explicitly identify the common origin.
                fig.add_trace(go.Scatter3d(
                    x=[0], y=[0], z=[0],
                    mode="markers+text",
                    marker=dict(size=8, color="#202020",
                                line=dict(color="white", width=1)),
                    text=["O (0, 0, 0)"],
                    textposition="bottom right",
                    name="Common origin O",
                    showlegend=False,
                    hovertemplate="Common origin O (0, 0, 0)<extra></extra>"
                ))

                def add_vector(name, vector, color, width=8, endpoint_label=None):
                    """Draw a vector from the origin with a clear arrowhead."""
                    vec = np.asarray(vector, dtype=float)
                    length = np.linalg.norm(vec)
                    if length < 1e-12:
                        return
                    unit = vec / length
                    helper = np.array([0.0, 0.0, 1.0])
                    if abs(np.dot(unit, helper)) > 0.90:
                        helper = np.array([0.0, 1.0, 0.0])
                    side = np.cross(unit, helper)
                    side = side / np.linalg.norm(side)
                    head_length = 0.16 * length
                    head_width = 0.075 * length
                    head_base = vec - head_length * unit
                    wing1 = head_base + head_width * side
                    wing2 = head_base - head_width * side

                    fig.add_trace(go.Scatter3d(
                        x=[0, vec[0], None, wing1[0], vec[0], None, wing2[0]],
                        y=[0, vec[1], None, wing1[1], vec[1], None, wing2[1]],
                        z=[0, vec[2], None, wing1[2], vec[2], None, wing2[2]],
                        mode="lines",
                        line=dict(color=color, width=width),
                        name=name,
                        hovertemplate=(
                            name + "<br>Coordinate 1=%{x:.3f}"
                            "<br>Coordinate 2=%{y:.3f}"
                            "<br>Coordinate 3=%{z:.3f}<extra></extra>"
                        )
                    ))
                    if endpoint_label:
                        fig.add_trace(go.Scatter3d(
                            x=[vec[0]], y=[vec[1]], z=[vec[2]],
                            mode="markers+text",
                            marker=dict(size=4, color=color),
                            text=[endpoint_label],
                            textposition="top center",
                            textfont=dict(size=13, color=color),
                            showlegend=False,
                            hovertemplate=(
                                endpoint_label +
                                "<br>(%{x:.3f}, %{y:.3f}, %{z:.3f})<extra></extra>"
                            )
                        ))

                def add_coordinate_steps(vector, count, prefix, color, fade=False):
                    """
                    Draw a tip-to-tail coordinate path:
                    O -> (v1,0,0) -> (v1,v2,0) -> (v1,v2,v3).
                    Each segment is parallel to one coordinate axis.
                    """
                    v1, v2, v3 = [float(v) for v in vector]
                    points = [
                        np.array([0.0, 0.0, 0.0]),
                        np.array([v1, 0.0, 0.0]),
                        np.array([v1, v2, 0.0]),
                        np.array([v1, v2, v3]),
                    ]
                    values = [v1, v2, v3]
                    axis_names = ["Axis 1", "Axis 2", "Axis 3"]
                    # Once the resultant vector is revealed, retain the
                    # component construction as a faint reference in the background.
                    component_opacity = 0.10 if fade else 1.0
                    for idx in range(min(count, 3)):
                        p0, p1 = points[idx], points[idx + 1]
                        fig.add_trace(go.Scatter3d(
                            x=[p0[0], p1[0]],
                            y=[p0[1], p1[1]],
                            z=[p0[2], p1[2]],
                            mode="lines+markers",
                            opacity=component_opacity,
                            line=dict(color=color, width=7, dash="dash"),
                            marker=dict(size=3, color=color),
                            name=f"{prefix}{idx+1} component",
                            showlegend=False,
                            hovertemplate=(
                                f"{prefix}{idx+1} = {values[idx]:.4f}"
                                f"<br>Parallel to {axis_names[idx]}<extra></extra>"
                            )
                        ))
                        midpoint = (p0 + p1) / 2
                        fig.add_trace(go.Scatter3d(
                            x=[midpoint[0]], y=[midpoint[1]], z=[midpoint[2]],
                            mode="text",
                            text=[f"{prefix}{idx+1} = {values[idx]:.4f}"],
                            textfont=dict(
                                size=12,
                                color=color if not fade else "rgba(22,134,91,0.12)"
                            ),
                            showlegend=False,
                            hoverinfo="skip"
                        ))

                # Show X coordinates progressively, then fade them into the
                # background as the complete X vector is drawn.
                add_coordinate_steps(
                    a, st.session_state.corr_x_components, "x", "#16865B",
                    fade=st.session_state.corr_x_resultant
                )
                if st.session_state.corr_x_resultant:
                    add_vector(
                        "Centred X vector", a, "#16865B", 11, endpoint_label="X"
                    )

                # Show Y coordinates progressively, followed by its resultant.
                # The Y coordinate components fade when the complete Y
                # vector is revealed, independently of the X construction.
                add_coordinate_steps(
                    b, st.session_state.corr_y_components, "y", "#2878C8",
                    fade=st.session_state.corr_y_resultant
                )
                if st.session_state.corr_y_resultant:
                    add_vector(
                        "Centred Y vector", b, "#2878C8", 11, endpoint_label="Y"
                    )

                # Projection and its perpendicular residual are shown last.
                if st.session_state.corr_show_projection:
                    add_vector(
                        "Projection of Y onto X", projection,
                        "#D28A18", 9, endpoint_label="P"
                    )
                    fig.add_trace(go.Scatter3d(
                        x=[projection[0], b[0]],
                        y=[projection[1], b[1]],
                        z=[projection[2], b[2]],
                        mode="lines",
                        line=dict(color="#B34B4B", width=6, dash="dash"),
                        name="Perpendicular component",
                        hovertemplate="Perpendicular component<extra></extra>"
                    ))

                    if np.linalg.norm(residual) > 1e-10:
                        tick = 0.12 * min(na, nb)
                        uhat = a / na
                        vhat = residual / np.linalg.norm(residual)
                        p1 = projection - tick * uhat
                        p2 = projection - tick * uhat + tick * vhat
                        p3 = projection + tick * vhat
                        fig.add_trace(go.Scatter3d(
                            x=[p1[0], p2[0], p3[0]],
                            y=[p1[1], p2[1], p3[1]],
                            z=[p1[2], p2[2], p3[2]],
                            mode="lines",
                            line=dict(color="#222222", width=5),
                            name="Right-angle marker",
                            showlegend=False,
                            hoverinfo="skip"
                        ))

                        angle = np.arccos(np.clip(r, -1, 1))
                        radius = 0.25 * min(na, nb)
                        t = np.linspace(0, angle, 60)
                        arc = radius * (
                            np.cos(t)[:, None] * uhat +
                            np.sin(t)[:, None] * vhat
                        )
                        fig.add_trace(go.Scatter3d(
                            x=arc[:, 0], y=arc[:, 1], z=arc[:, 2],
                            mode="lines",
                            line=dict(color="#222222", width=5),
                            name="Angle θ",
                            showlegend=False,
                            hoverinfo="skip"
                        ))
                        mid = arc[len(arc) // 2]
                        fig.add_trace(go.Scatter3d(
                            x=[mid[0]], y=[mid[1]], z=[mid[2]],
                            mode="text",
                            text=["θ"],
                            textfont=dict(size=18, color="#111111"),
                            showlegend=False,
                            hoverinfo="skip"
                        ))

                all_pts = np.vstack([np.zeros(3), a, b, projection])
                mins, maxs = all_pts.min(axis=0), all_pts.max(axis=0)
                centre = (mins + maxs) / 2
                half = max((maxs - mins).max() / 2, 1.0) * 1.25

                fig.update_layout(
                    title="Interactive 3D vector construction — drag to rotate",
                    scene=dict(
                        xaxis=dict(title="Observation 1", range=[centre[0]-half, centre[0]+half]),
                        yaxis=dict(title="Observation 2", range=[centre[1]-half, centre[1]+half]),
                        zaxis=dict(title="Observation 3", range=[centre[2]-half, centre[2]+half]),
                        aspectmode="cube",
                        camera=dict(eye=dict(x=1.55, y=1.55, z=1.25))
                    ),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                                xanchor="left", x=0),
                    margin=dict(l=0, r=0, t=85, b=0),
                    height=680
                )
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displaylogo": False, "scrollZoom": True},
                    key="correlation_staged_3d_plot"
                )
                if (st.session_state.corr_x_components == 0 and
                    not st.session_state.corr_x_resultant and
                    st.session_state.corr_y_components == 0 and
                    not st.session_state.corr_y_resultant and
                    not st.session_state.corr_show_projection):
                    st.info("Begin with **1. Reveal x₁**. The coordinate components will appear one at a time.")
                st.caption(
                    "Rotate: click and drag. Zoom: use the scroll wheel or trackpad. "
                    "Pan: right-click and drag. Use the camera controls to reset the view."
                )
    except Exception:
        st.error("Please enter exactly three numeric observations for X and Y, separated by commas.")

    st.markdown("### Why is r restricted to values between −1 and +1?")
    st.write(
        "We have shown that Pearson's correlation coefficient is the cosine "
        "of the angle between the two centred vectors:"
    )
    st.latex(r"r=\cos\theta")
    st.write(
        "The angle between two non-zero vectors, measured as the smaller angle, "
        "can range from 0° to 180°:"
    )
    st.latex(r"0^\circ\leq\theta\leq180^\circ")
    st.write(
        "For every angle in this range, the cosine function always lies between "
        "−1 and +1. It can never exceed these limits:"
    )
    st.latex(
        r"-1\leq\cos\theta\leq+1"
        r"\qquad\Longrightarrow\qquad"
        r"\boxed{-1\leq r\leq+1}"
    )
    st.markdown("""
- **θ = 0°:** vectors point in the same direction; cos θ = +1 and r = +1.
- **θ = 90°:** vectors are perpendicular; cos θ = 0 and r = 0.
- **θ = 180°:** vectors point in opposite directions; cos θ = −1 and r = −1.

Therefore, the limits of Pearson's correlation coefficient follow directly from
the limits of the cosine function. They are not arbitrary mathematical restrictions.

A value of zero means no **linear** correlation; it does not necessarily mean that
the variables are unrelated.
""")

st.divider()
st.caption("Biostatistics Teaching Lab | Lecture 5 – Correlation")
