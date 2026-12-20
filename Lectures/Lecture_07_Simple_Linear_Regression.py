import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Lecture 7 | Simple Linear Regression", page_icon="📈", layout="wide")
st.title("📈 Lecture 7: Introduction to Simple Linear Regression")
st.caption("BP801T – Biostatistics and Research Methodology | Unit II")

st.markdown("""
### Learning objectives
By the end of this lecture, you should be able to:
1. Define regression and explain its purpose.
2. Explain the historical origin of the term regression.
3. Explain regression of Y on X.
4. Identify predictor and response variables.
5. Interpret the regression equation, intercept and slope.
6. Distinguish correlation from regression.
""")
st.info("Connection with Lecture 5: correlation describes the direction and strength of linear association. Regression models the relationship with an equation that can be used to estimate a response.")

st.header("1. Begin with a small dataset")
st.write("A researcher studies the relationship between drug concentration in a test system and measured response. These five observations are illustrative teaching data.")
data = pd.DataFrame({
    "Experiment": [1, 2, 3, 4, 5],
    "Drug concentration (X)": [1, 2, 3, 4, 5],
    "Measured response (Y)": [2, 3, 5, 4, 6],
})
st.dataframe(data, hide_index=True, use_container_width=True)
fig, ax = plt.subplots()
ax.scatter(data.iloc[:, 1], data.iloc[:, 2], s=85)
for _, row in data.iterrows():
    ax.annotate(f"({row.iloc[1]}, {row.iloc[2]})", (row.iloc[1], row.iloc[2]), xytext=(6, 7), textcoords="offset points")
ax.set(xlabel="Drug concentration, X", ylabel="Measured response, Y", title="Scatter plot of concentration and response")
ax.grid(alpha=0.25)
st.pyplot(fig)
plt.close(fig)
st.markdown("**Think:** Does Y generally tend to increase as X increases? Do all points lie exactly on one straight line? If X is known, could we estimate the response expected on average? The last question leads to regression.")

st.header("2. From correlation to regression")
c1, c2 = st.columns(2)
with c1:
    st.subheader("Correlation")
    st.markdown("- Measures direction and strength of linear association.\\n- Summarised by Pearson's correlation coefficient, *r*.\\n- Treats X and Y symmetrically.\\n- Does not by itself provide an equation for predicting Y from X.")
with c2:
    st.subheader("Regression")
    st.markdown("- Describes a relationship through a mathematical model.\\n- Specifies which variable is being estimated.\\n- Regression of Y on X uses X to estimate expected Y.\\n- Provides an equation for estimation within an appropriate range.")
st.warning("Association or regression does not automatically establish that X causes Y. Causal interpretation requires an appropriate study design and supporting assumptions.")

st.header("3. What is regression?")
st.markdown("""
**Regression analysis** is a statistical method used to describe the relationship between a response (dependent) variable and one or more predictor (independent) variables, and to estimate the expected response for specified predictor values.

In **simple linear regression**, there is one predictor (X), one response (Y), and the expected response is represented by a straight-line relationship with X.
""")
with st.expander("Why is it called regression? A brief historical note"):
    st.markdown("""
    The term is associated with **Sir Francis Galton**, who studied relationships such as the heights of parents and offspring. He observed that offspring of unusually tall or short parents tended, on average, to have heights that were less extreme than the parental values. He called this *regression towards mediocrity*, later commonly expressed as regression towards the mean.

    This historical observation gave the method its name. Modern regression is much broader and is used in pharmaceutical sciences, clinical research, manufacturing and public health. It does not mean that every individual observation moves back towards the mean.
    """)

st.header("4. What does regression of Y on X mean?")
st.markdown("""
**Regression of Y on X** means that we use observed values of X to model or estimate the expected value of Y.

| Symbol | Role | Meaning |
|---|---|---|
| X | Predictor / independent variable | Value supplied to the model |
| Y | Response / dependent variable | Outcome to be understood or estimated |
| Ŷ | Predicted response | Value estimated by the regression equation |

The direction matters. Regression of Y on X is not the same fitted model as regression of X on Y. Choose the direction according to the research question.
""")
st.code("Regression of Y on X:  X  →  regression model  →  Ŷ", language="text")
st.caption("The arrow represents the direction of estimation; it does not prove cause and effect.")

st.header("5. The simple linear regression equation")
st.latex(r"\\hat{Y} = b_0 + b_1X")
st.markdown("""
- **Ŷ:** estimated or predicted response.
- **X:** specified predictor value.
- **b₀:** intercept.
- **b₁:** slope.

The coefficients are calculated from observed data. Their calculation using the least squares method is covered in Lecture 8.
""")

st.header("6. Explore the intercept and slope")
st.write("Change the intercept and slope. Observe how the fitted straight line changes. This is an illustrative equation, not a line fitted to the five observations above.")
left, right = st.columns(2)
with left:
    b0 = st.slider("Intercept (b₀)", -5.0, 15.0, 2.0, 0.5)
with right:
    b1 = st.slider("Slope (b₁)", -3.0, 4.0, 1.5, 0.5)
st.latex(r"\\hat{Y} = " + f"{b0:g}" + (" + " if b1 >= 0 else " - ") + f"{abs(b1):g}X")
xx = np.linspace(0, 10, 100)
fig, ax = plt.subplots()

# Interactive line controlled by the b0 and b1 sliders
ax.plot(
    xx,
    b0 + b1 * xx,
    linewidth=2,
    label="Interactive line: Ŷ = b₀ + b₁X",
)

# Observed data points from the five-observation example in Section 1
observed_x = data["Drug concentration (X)"].to_numpy()
observed_y = data["Measured response (Y)"].to_numpy()
ax.scatter(
    observed_x,
    observed_y,
    s=85,
    marker="o",
    edgecolors="black",
    label="Observed data points",
    zorder=3,
)

ax.set(
    xlabel="Predictor X",
    ylabel="Response Y / predicted response Ŷ",
    title="Interactive regression line with observed data points",
)
ax.grid(alpha=0.25)
ax.legend()
st.pyplot(fig)
plt.close(fig)

st.caption(
    "The dots are the five observed data points. The line changes when you "
    "move the sliders; it is an illustrative line and is not automatically "
    "fitted to these points. In Lecture 8, we will calculate the least-squares "
    "line that best fits the observed data."
)
direction = "increases" if b1 > 0 else "decreases" if b1 < 0 else "does not change"
st.markdown(f"""
- **Intercept = {b0:g}:** estimated response when X = 0.
- **Slope = {b1:g}:** for every one-unit increase in X, estimated Y {direction} by {abs(b1):g} units.
""")
st.caption("The intercept may not have a useful practical interpretation if X = 0 is scientifically meaningless or outside the observed range.")

st.header("7. Positive, negative and zero slopes")
cols = st.columns(3)
for col, (name, slope, desc) in zip(cols, [
    ("Positive slope", 1.5, "As X increases, estimated Y increases."),
    ("Negative slope", -1.0, "As X increases, estimated Y decreases."),
    ("Zero slope", 0.0, "The fitted line is horizontal."),
]):
    with col:
        st.markdown(f"**{name}**")
        st.latex(r"\\hat{Y} = 3 " + ("+" if slope >= 0 else "-") + f"{abs(slope):g}X")
        x = np.arange(5)
        fig, ax = plt.subplots(figsize=(3.2, 2.2))
        ax.plot(x, 3 + slope*x, marker="o")
        ax.set_xlabel("X")
        ax.set_ylabel("Ŷ")
        ax.grid(alpha=0.25)
        st.pyplot(fig)
        plt.close(fig)
        st.caption(desc)

st.header("8. Using a regression equation")
st.markdown("Suppose an illustrative fitted equation is:")
st.latex(r"\\hat{Y} = 10 + 2X")
st.write("If X = 3, then Ŷ = 10 + 2(3) = 16. The estimated response is 16 units; an individual observed response is not guaranteed to equal 16.")
x_value = st.number_input("Enter a value of X", min_value=0.0, max_value=20.0, value=3.0, step=0.5)
st.metric("Estimated response", f"{10 + 2*x_value:.2f}", help="Calculated using the illustrative equation Ŷ = 10 + 2X.")
st.caption("This is substitution into a given equation. Lecture 8 will show how to calculate the equation from data.")

st.header("9. Check your understanding")
questions = [
    ("In regression of Y on X, which variable is used to estimate the other?", ["Y estimates X", "X estimates Y", "Neither", "Both are always estimated together"], 1, "X is the predictor and Y is the response."),
    ("In Ŷ = b₀ + b₁X, what does b₁ represent?", ["Sample size", "Correlation coefficient", "Slope", "Predicted value when X is 1"], 2, "b₁ is the slope: expected change in Ŷ for a one-unit increase in X."),
    ("If the slope is negative, what happens to estimated Y as X increases?", ["It tends to decrease", "It tends to increase", "It remains constant", "It becomes zero"], 0, "A negative slope describes a downward trend."),
    ("What does the intercept represent mathematically?", ["X when Y is zero", "Estimated Y when X is zero", "Average of X and Y", "Strength of association"], 1, "The intercept is the fitted response at X = 0."),
    ("Which statement best distinguishes correlation from regression?", ["Correlation predicts Y; regression measures association", "They are identical", "Correlation measures association; regression models a response using predictors", "Regression always proves causation"], 2, "Correlation summarises direction and strength; regression specifies a model for estimating a response."),
]
with st.form("lecture7_quiz"):
    answers = []
    for i, (q, opts, correct, explanation) in enumerate(questions):
        st.markdown(f"**Q{i+1}. {q}**")
        answers.append(st.radio("Choose one answer", range(len(opts)), format_func=lambda j, options=opts: options[j], index=None, key=f"lecture7_q{i}"))
    submitted = st.form_submit_button("Check my answers", type="primary")
if submitted:
    if any(a is None for a in answers):
        st.warning("Please answer all five questions before checking.")
    else:
        score = sum(a == q[2] for a, q in zip(answers, questions))
        st.success(f"Your score: {score} / 5")
        for i, (a, q) in enumerate(zip(answers, questions)):
            st.write(f"Q{i+1}: " + ("Correct." if a == q[2] else f"Correct answer: {q[1][q[2]]}"))
            st.caption(q[3])

st.header("10. Lecture summary")
st.markdown("""
- Regression describes a relationship through a mathematical model.
- Simple linear regression uses one predictor and models the expected response with a straight line.
- In regression of Y on X, X is the predictor and Y is the response.
- The equation is **Ŷ = b₀ + b₁X**.
- The intercept is estimated Y at X = 0.
- The slope is the expected change in estimated Y for a one-unit increase in X.
- Regression supports estimation but does not automatically establish causation.
""")
st.success("Next: Lecture 8 – Least Squares Method. We will calculate slope and intercept from observed data, understand residuals, and see why the least squares line is selected.")
