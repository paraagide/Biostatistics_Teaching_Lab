import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="Lecture 5 | Correlation", page_icon="🔗", layout="wide")
st.title("🔗 Lecture 5: Correlation")
st.caption("BP801T Biostatistics and Research Methodology | Interactive learning module")

def load_workbook(uploaded_file):
    if uploaded_file is not None:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            return {"Uploaded data": pd.read_csv(uploaded_file)}
        if name.endswith((".xlsx", ".xls")):
            return pd.read_excel(uploaded_file, sheet_name=None)
        raise ValueError("Upload an Excel or CSV file.")
    paths = [
        Path(__file__).resolve().parent.parent / "data" / "Health_Records_Teaching_Dataset.xlsx",
        Path("data/Health_Records_Teaching_Dataset.xlsx"),
    ]
    for path in paths:
        if path.exists():
            return pd.read_excel(path, sheet_name=None)
    return None

def clean_pair(frame, xcol, ycol):
    pair = frame[[xcol, ycol]].copy()
    pair[xcol] = pd.to_numeric(pair[xcol], errors="coerce")
    pair[ycol] = pd.to_numeric(pair[ycol], errors="coerce")
    return pair.dropna().reset_index(drop=True)

def scatter_plot(frame, xcol, ycol, title):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(frame[xcol], frame[ycol], alpha=.75)
    ax.set(xlabel=xcol, ylabel=ycol, title=title)
    ax.grid(alpha=.25)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

tabs = st.tabs(["1. Meaning & importance", "2. Explore dataset", "3. Covariance laboratory",
                "4. Z-scores & Pearson r", "5. Correlation as an angle"])

with tabs[0]:
    st.header("What does correlation mean?")
    st.write("**Correlation** describes the direction and strength of association between two variables. It helps us understand whether values of one variable tend to change systematically when values of another variable change.")
    cols = st.columns(3)
    cols[0].metric("Positive", "↑ X, ↑ Y")
    cols[1].metric("Negative", "↑ X, ↓ Y")
    cols[2].metric("Near zero", "No linear trend")
    st.info("Correlation describes association, not causation. A third variable, selection effects or chance may explain an observed association.")
    st.subheader("Why is correlation useful in pharmacy and health sciences?")
    st.markdown("""
    - Explore the association between **age and systolic blood pressure**.
    - Examine **body weight and BMI**.
    - Study **HbA1c and other health indicators**.
    - Investigate **tablet hardness and disintegration time** in formulation development.
    - Identify variables that may be useful in prediction, modelling or further experimental work.
    """)
    st.subheader("Three broad visual patterns")
    st.write("A positive trend rises from left to right; a negative trend falls; a weak or absent linear trend has no clear straight-line direction. Inspect direction, form, spread, clusters and outliers before calculating a coefficient.")

with tabs[1]:
    st.header("Explore a pair of variables from the teaching workbook")
    st.write("Select two numerical variables and a sample size. The sample remains fixed while you inspect it; it changes only when you press the refresh button.")
    uploaded = st.file_uploader("Optional: upload your own Excel or CSV file", type=["xlsx", "xls", "csv"], key="corr_upload")
    try:
        workbook = load_workbook(uploaded)
    except Exception as exc:
        st.error(f"Could not read file: {exc}")
        st.stop()
    if workbook is None:
        st.warning("Place Health_Records_Teaching_Dataset.xlsx in the repository data folder, or upload a workbook.")
        st.stop()
    sheet = st.selectbox("Worksheet", list(workbook.keys()), key="corr_sheet")
    data = workbook[sheet].copy()
    numeric_cols = [c for c in data.columns if pd.api.types.is_numeric_dtype(data[c]) and c.lower() != "id"]
    if len(numeric_cols) < 2:
        st.warning("At least two numerical columns are required.")
    else:
        cm = data[numeric_cols].corr()
        suggestions = []
        for i, a in enumerate(numeric_cols):
            for b in numeric_cols[i+1:]:
                v = cm.loc[a, b]
                if pd.notna(v):
                    suggestions.append((abs(v), a, b, v))
        suggestions.sort(reverse=True)
        if suggestions:
            st.caption("Examples of pairs with relatively strong linear association in the full worksheet:")
            st.dataframe(pd.DataFrame([{"X": a, "Y": b, "Full-sheet r": round(v, 3)}
                                       for _, a, b, v in suggestions[:5]]),
                         hide_index=True, use_container_width=True)
        c1, c2 = st.columns(2)
        xcol = c1.selectbox("Choose X variable", numeric_cols, key="corr_xcol")
        ycol = c2.selectbox("Choose Y variable", [c for c in numeric_cols if c != xcol], key="corr_ycol")
        valid = clean_pair(data, xcol, ycol)
        if len(valid) < 3:
            st.warning("The selected pair has fewer than three complete observations.")
        else:
            n = st.number_input("Number of observations", min_value=3, max_value=len(valid),
                                value=min(30, len(valid)), step=1, key="corr_n")
            if st.button("Generate / refresh sample", key="corr_generate"):
                st.session_state["corr_dataset_sample"] = valid.sample(n=int(n)).reset_index(drop=True)
                st.session_state["corr_dataset_meta"] = (sheet, xcol, ycol, int(n))
            current = (sheet, xcol, ycol, int(n))
            if st.session_state.get("corr_dataset_meta") != current:
                st.info("Your selections have changed. Press **Generate / refresh sample** to apply them.")
            elif "corr_dataset_sample" in st.session_state:
                sampled = st.session_state["corr_dataset_sample"]
                st.dataframe(sampled, hide_index=True, use_container_width=True)
                scatter_plot(sampled, xcol, ycol, f"{ycol} against {xcol}")
                st.write(f"Sample covariance = **{sampled[xcol].cov(sampled[ycol]):.5f}**")
                st.write(f"Sample Pearson correlation r = **{sampled[xcol].corr(sampled[ycol]):.5f}**")
            else:
                st.caption("Press the button to generate your first sample.")

with tabs[2]:
    st.header("Covariance laboratory: enter three pairs")
    st.write("Enter three X–Y observations. The app calculates the means, deviations, products of deviations and sample covariance, and draws the scatter diagram.")
    starter = pd.DataFrame({"X": [2.0, 4.0, 6.0], "Y": [3.0, 5.0, 8.0]})
    entered = st.data_editor(starter, num_rows="fixed", hide_index=True, use_container_width=True, key="covariance_editor")
    if entered[["X", "Y"]].notna().all().all():
        x, y = entered["X"].to_numpy(float), entered["Y"].to_numpy(float)
        xb, yb = x.mean(), y.mean()
        dx, dy = x-xb, y-yb
        products = dx*dy
        detail = pd.DataFrame({"X": x, "Y": y, "X − X̄": dx, "Y − Ȳ": dy,
                               "(X − X̄)(Y − Ȳ)": products})
        st.dataframe(detail.round(4), hide_index=True, use_container_width=True)
        cov = float(products.sum()/(len(x)-1))
        c1, c2, c3 = st.columns(3)
        c1.metric("Mean of X", f"{xb:.4f}")
        c2.metric("Mean of Y", f"{yb:.4f}")
        c3.metric("Sample covariance", f"{cov:.4f}")
        st.latex(r"s_{xy}=\frac{\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})}{n-1}")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(x, y, s=75)
        for i, (xi, yi) in enumerate(zip(x, y), start=1):
            ax.annotate(str(i), (xi, yi), xytext=(5, 5), textcoords="offset points")
        ax.set(xlabel="X", ylabel="Y", title="Your three XY pairs")
        ax.grid(alpha=.25); fig.tight_layout(); st.pyplot(fig); plt.close(fig)
        st.write("Positive covariance means deviations tend to have the same sign; negative covariance means they tend to have opposite signs. Its numerical magnitude is scale-dependent.")
        with st.expander("Why covariance magnitude can confuse interpretation"):
            st.write("Multiplying X by a constant a and Y by a constant b multiplies covariance by ab. Changing units therefore changes covariance even though the point pattern and correlation remain unchanged.")
            demo = pd.DataFrame({
                "Example": ["Clear trend, small scale", "Less clear trend, large scale"],
                "Covariance": [
                    pd.Series([1, 2, 3]).cov(pd.Series([1.1, 2.0, 2.9])),
                    pd.Series([100, 200, 300]).cov(pd.Series([80, 260, 220]))
                ]})
            st.dataframe(demo, hide_index=True, use_container_width=True)
    else:
        st.info("Enter numeric values in all six cells to calculate covariance.")

with tabs[3]:
    st.header("Standardisation: from covariance to correlation")
    st.write("A Z-score expresses an observation as its distance from the mean, measured in standard deviations.")
    st.latex(r"z_{x_i}=\frac{x_i-\bar{x}}{s_x}\qquad z_{y_i}=\frac{y_i-\bar{y}}{s_y}")
    st.write("Pearson's correlation is the average product of the paired standardised deviations:")
    st.latex(r"r=\frac{1}{n-1}\sum_{i=1}^{n}z_{x_i}z_{y_i}")
    st.write("Substitute the definitions of the two Z-scores:")
    st.latex(r"r=\frac{1}{n-1}\sum_{i=1}^{n}\left(\frac{x_i-\bar{x}}{s_x}\right)\left(\frac{y_i-\bar{y}}{s_y}\right)")
    st.latex(r"\boxed{r=\frac{\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})}{(n-1)s_xs_y}}")
    st.write("Since sample covariance is the numerator divided by n − 1:")
    st.latex(r"\boxed{r=\frac{s_{xy}}{s_xs_y}}")
    st.markdown("""
    - Dividing by standard deviations removes measurement units.
    - The coefficient is dimensionless and unchanged by linear unit conversions.
    - The sign describes direction; the absolute value describes strength of a **linear** association.
    """)
    st.warning("Pearson's r measures linear association. A curved relationship can be strong but have r near zero. Outliers can influence r.")

with tabs[4]:
    st.header("Why is Pearson's r the cosine of an angle?")
    st.write("Use exactly three paired observations. Each variable is represented by deviations from its own mean. The three deviations become coordinates of a vector in three-dimensional space.")
    left, right = st.columns(2)
    with left:
        st.markdown("**Enter three X observations**")
        xv = [st.number_input(f"X{i}", value=float(v), key=f"vec_x{i}") for i, v in enumerate([2., 4., 6.], 1)]
    with right:
        st.markdown("**Enter three Y observations**")
        yv = [st.number_input(f"Y{i}", value=float(v), key=f"vec_y{i}") for i, v in enumerate([3., 5., 8.], 1)]
    x, y = np.asarray(xv), np.asarray(yv)
    dx, dy = x-x.mean(), y-y.mean()
    nx, ny = float(np.linalg.norm(dx)), float(np.linalg.norm(dy))
    st.write(f"X̄ = {x.mean():.4f}; Ȳ = {y.mean():.4f}")
    st.latex(r"\vec{X}=(x_1-\bar{x},\ x_2-\bar{x},\ x_3-\bar{x})")
    st.latex(r"\vec{Y}=(y_1-\bar{y},\ y_2-\bar{y},\ y_3-\bar{y})")
    st.write(f"Deviation vector X = **({dx[0]:.3f}, {dx[1]:.3f}, {dx[2]:.3f})**")
    st.write(f"Deviation vector Y = **({dy[0]:.3f}, {dy[1]:.3f}, {dy[2]:.3f})**")
    if nx < 1e-12 or ny < 1e-12:
        st.warning("At least one variable has no variation. Its standard deviation is zero, so correlation and the angle are undefined.")
    else:
        dot = float(np.dot(dx, dy))
        cosine = float(np.clip(dot/(nx*ny), -1, 1))
        theta = float(np.degrees(np.arccos(cosine)))
        r = float(np.corrcoef(x, y)[0, 1])
        show_projection = st.button("Show projection of Y on X", key="show_projection")
        if show_projection:
            st.session_state["show_vec_projection"] = True
        projection = (dot/(nx**2))*dx
        fig = plt.figure(figsize=(8, 6))
        ax = fig.add_subplot(111, projection="3d")
        zero = np.zeros(3)
        ax.quiver(*zero, *dx, color="tab:blue", arrow_length_ratio=.12, linewidth=2)
        ax.quiver(*zero, *dy, color="tab:orange", arrow_length_ratio=.12, linewidth=2)
        if st.session_state.get("show_vec_projection", False):
            ax.quiver(*zero, *projection, color="tab:green", arrow_length_ratio=.12, linewidth=2)
            ax.plot([dy[0], projection[0]], [dy[1], projection[1]],
                    [dy[2], projection[2]], linestyle="--", color="gray")
        ax.set_xlabel("Observation 1 deviation")
        ax.set_ylabel("Observation 2 deviation")
        ax.set_zlabel("Observation 3 deviation")
        ax.set_title("Centred deviation vectors in 3D")
        lim = max(float(np.max(np.abs(np.r_[dx, dy])))*1.25, 1)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-lim, lim)
        st.pyplot(fig); plt.close(fig)
        st.markdown("**The two dot-product expressions**")
        st.latex(r"\vec{X}\cdot\vec{Y}=|\vec{X}|\,|\vec{Y}|\cos\theta")
        st.latex(r"\vec{X}\cdot\vec{Y}=\sum_{i=1}^{3}(x_i-\bar{x})(y_i-\bar{y})")
        st.write(f"Dot product = **{dot:.5f}**; |X| = **{nx:.5f}**; |Y| = **{ny:.5f}**.")
        st.latex(r"\cos\theta=\frac{\vec{X}\cdot\vec{Y}}{|\vec{X}|\,|\vec{Y}|}")
        st.write(f"θ = **{theta:.3f}°** and cos θ = **{cosine:.5f}**.")
        st.latex(r"r=\frac{\sum (x_i-\bar{x})(y_i-\bar{y})}{\sqrt{\sum (x_i-\bar{x})^2}\sqrt{\sum (y_i-\bar{y})^2}}")
        st.success(f"For these three observations, Pearson r = {r:.5f} and cos θ = {cosine:.5f}. They are equal apart from numerical rounding.")
        st.subheader("Why the limits are +1 and −1")
        st.latex(r"r=\cos\theta")
        st.markdown("""
        - θ = 0°: vectors point in the same direction; cos θ = +1, perfect positive linear correlation.
        - θ = 180°: vectors point in opposite directions; cos θ = −1, perfect negative linear correlation.
        - For 0° ≤ θ ≤ 180°, cosine lies between −1 and +1. Therefore **−1 ≤ r ≤ +1**.
        """)
        st.caption("The centred three-component vectors lie in the plane whose coordinates sum to zero, but they are still vectors in 3D space. The angle is the ordinary Euclidean angle between them.")

st.divider()
st.subheader("Lecture 5 · Key takeaways")
st.markdown("""
1. A scatter diagram reveals direction, form and possible strength of association.
2. Covariance indicates direction, but its magnitude depends on measurement scale.
3. Standardising both variables produces the dimensionless Pearson correlation coefficient.
4. Pearson's r is the cosine of the angle between centred deviation vectors.
5. Correlation is not proof of causation.
""")
