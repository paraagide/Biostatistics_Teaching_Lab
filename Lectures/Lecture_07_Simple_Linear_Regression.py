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
| $\\hat{Y}$ | Predicted response | Value estimated by the regression equation |

The direction matters. Regression of Y on X is not the same fitted model as regression of X on Y. Choose the direction according to the research question.
""")
st.markdown("**Regression of Y on X:** X → regression model → predicted response")
st.latex(r"\hat{Y}")
st.caption("The arrow represents the direction of estimation; it does not prove cause and effect.")

st.header("5. The simple linear regression equation")
st.latex(r"\hat{Y} = b_0 + b_1X")
st.markdown("""
- **$\\hat{Y}$:** estimated or predicted response.
- **X:** specified predictor value.
- **b₀:** intercept.
- **b₁:** slope.

The coefficients are calculated from observed data. Their calculation using the least squares method is covered in Lecture 8.
""")

st.header("6. Explore the intercept and slope by dragging the line")
st.write(
    "Drag either blue endpoint. The app recalculates the line equation, slope, "
    "intercept, predicted values and residuals. The teal vertical segments and "
    "the table update together as you move the line."
)

import streamlit.components.v1 as components

# A self-contained SVG interaction: drag either blue endpoint to rotate or
# translate the line. The five observed data points are fixed in place.
interactive_line_html = r"""
<div style="font-family:Arial,sans-serif;width:100%;color:#222">
  <div style="display:flex;gap:18px;flex-wrap:wrap;margin:4px 0 10px;font-size:13px">
    <span><span style="color:#2563eb;font-weight:bold">●</span> Draggable line handles</span>
    <span><span style="color:#dc2626;font-weight:bold">●</span> Observed data points</span>
    <span><span style="color:#0f766e;font-weight:bold">━</span> Residual (vertical distance)</span>
  </div>
  <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
    <div style="flex:1 1 430px;min-width:280px">
      <svg id="regplot" viewBox="0 0 760 430" style="width:100%;border:1px solid #ddd;border-radius:10px;background:#fff;touch-action:none">
        <g id="grid" stroke="#e5e7eb" stroke-width="1"></g>
        <g id="axes" stroke="#333" stroke-width="1.5"></g>
        <g fill="#333" font-size="12" id="ticks"></g>
        <text x="380" y="418" text-anchor="middle" font-size="14" fill="#222">Predictor X</text>
        <text x="18" y="205" text-anchor="middle" font-size="14" fill="#222" transform="rotate(-90 18 205)">Response Y</text>
        <g id="residuals"></g>
        <g id="obs"></g>
        <line id="fitline" x1="0" y1="0" x2="0" y2="0" stroke="#2563eb" stroke-width="4" stroke-linecap="round" />
        <circle id="handle1" r="10" fill="#2563eb" stroke="#fff" stroke-width="3" style="cursor:grab" />
        <circle id="handle2" r="10" fill="#2563eb" stroke="#fff" stroke-width="3" style="cursor:grab" />
      </svg>
      <div id="equation" style="font-size:19px;font-weight:600;margin-top:9px;color:#1d4ed8"></div>
      <div id="coefficients" style="font-size:14px;margin-top:4px"></div>
      <div id="interpretation" style="font-size:13px;margin-top:5px;color:#444"></div>
    </div>
    <div style="flex:1 1 280px;min-width:260px">
      <div style="font-size:15px;font-weight:700;margin:3px 0 8px">Predictions and residuals</div>
      <div style="overflow-x:auto">
        <table style="border-collapse:collapse;width:100%;font-size:13px;text-align:right">
          <thead><tr style="background:#eef2ff">
            <th style="padding:7px 5px;border:1px solid #cbd5e1">X</th>
            <th style="padding:7px 5px;border:1px solid #cbd5e1">Observed Y</th>
            <th style="padding:7px 5px;border:1px solid #cbd5e1">Predicted ŷ</th>
            <th style="padding:7px 5px;border:1px solid #cbd5e1">Residual e</th>
          </tr></thead>
          <tbody id="residualTable"></tbody>
        </table>
      </div>
      <div id="residualGuide" style="font-size:12px;line-height:1.5;margin-top:9px;color:#444"></div>
    </div>
  </div>
  <div style="font-size:12px;color:#666;margin-top:10px">Drag either blue handle. The red observations remain fixed. Teal vertical segments show observed Y minus predicted ŷ. This is an exploratory line, not yet the least-squares line.</div>
</div>
<script>
(() => {
  const svg=document.getElementById('regplot');
  const grid=document.getElementById('grid'), axes=document.getElementById('axes'), ticks=document.getElementById('ticks');
  const obs=document.getElementById('obs'), residuals=document.getElementById('residuals'), line=document.getElementById('fitline');
  const h1=document.getElementById('handle1'), h2=document.getElementById('handle2');
  const eq=document.getElementById('equation'), coeff=document.getElementById('coefficients');
  const interp=document.getElementById('interpretation'), tbody=document.getElementById('residualTable'), guide=document.getElementById('residualGuide');
  const L=65,R=735,T=25,B=385, xmin=0,xmax=10,ymin=-2,ymax=12;
  const sx=x=>L+(x-xmin)/(xmax-xmin)*(R-L);
  const sy=y=>B-(y-ymin)/(ymax-ymin)*(B-T);
  const dx=p=>xmin+(p.x-L)/(R-L)*(xmax-xmin);
  const dy=p=>ymin+(B-p.y)/(B-T)*(ymax-ymin);
  const NS='http://www.w3.org/2000/svg';
  for(let x=0;x<=10;x++){let X=sx(x);grid.insertAdjacentHTML('beforeend',`<line x1="${X}" y1="${T}" x2="${X}" y2="${B}"/>`);ticks.insertAdjacentHTML('beforeend',`<text x="${X}" y="${B+20}" text-anchor="middle">${x}</text>`)}
  for(let y=-2;y<=12;y+=2){let Y=sy(y);grid.insertAdjacentHTML('beforeend',`<line x1="${L}" y1="${Y}" x2="${R}" y2="${Y}"/>`);ticks.insertAdjacentHTML('beforeend',`<text x="${L-12}" y="${Y+4}" text-anchor="end">${y}</text>`)}
  axes.innerHTML=`<line x1="${L}" y1="${T}" x2="${L}" y2="${B}"/><line x1="${L}" y1="${B}" x2="${R}" y2="${B}"/>`;
  const points=[[1,2],[2,3],[3,5],[4,4],[5,6]];
  points.forEach(([x,y])=>{let c=document.createElementNS(NS,'circle');c.setAttribute('cx',sx(x));c.setAttribute('cy',sy(y));c.setAttribute('r',7);c.setAttribute('fill','#dc2626');c.setAttribute('stroke','#fff');c.setAttribute('stroke-width','2');obs.appendChild(c)});
  let a={x:sx(0),y:sy(1)}, b={x:sx(8),y:sy(9)};
  let active=null;
  function clamp(v,lo,hi){return Math.max(lo,Math.min(hi,v))}
  function fmt(v){return (v>=0?'+':'−')+Math.abs(v).toFixed(2)}
  function update(){
    h1.setAttribute('cx',a.x);h1.setAttribute('cy',a.y);h2.setAttribute('cx',b.x);h2.setAttribute('cy',b.y);
    line.setAttribute('x1',a.x);line.setAttribute('y1',a.y);line.setAttribute('x2',b.x);line.setAttribute('y2',b.y);
    const x1=dx(a),y1=dy(a),x2=dx(b),y2=dy(b);
    const m=(y2-y1)/(x2-x1),c=y1-m*x1;
    eq.textContent='ŷ = '+c.toFixed(2)+' '+(m<0?'−':'+')+' '+Math.abs(m).toFixed(2)+'X';
    coeff.textContent='Slope (b₁) = '+m.toFixed(3)+'   |   Intercept (b₀) = '+c.toFixed(3);
    interp.textContent=m>0?'For every 1-unit increase in X, the line’s predicted Y increases by '+m.toFixed(2)+' units.':m<0?'For every 1-unit increase in X, the line’s predicted Y decreases by '+Math.abs(m).toFixed(2)+' units.':'The line is horizontal: predicted Y does not change as X changes.';
    residuals.innerHTML=''; tbody.innerHTML='';
    points.forEach(([x,y])=>{
      const yhat=c+m*x, e=y-yhat;
      const seg=document.createElementNS(NS,'line');
      seg.setAttribute('x1',sx(x));seg.setAttribute('x2',sx(x));
      seg.setAttribute('y1',sy(y));seg.setAttribute('y2',sy(yhat));
      seg.setAttribute('stroke','#0f766e');seg.setAttribute('stroke-width','3');seg.setAttribute('stroke-dasharray','5 3');
      residuals.appendChild(seg);
      const tr=document.createElement('tr');
      const vals=[x,y,yhat.toFixed(2),fmt(e)];
      vals.forEach(v=>{const td=document.createElement('td');td.textContent=v;td.style='padding:7px 5px;border:1px solid #cbd5e1';tr.appendChild(td)});
      tbody.appendChild(tr);
    });
    guide.innerHTML='<b>Residual = observed Y − predicted ŷ.</b><br>Positive residual: point is above the line. Negative residual: point is below the line. Zero residual: point lies on the line.';
  }
  function pointerPos(e){const pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;const p=pt.matrixTransform(svg.getScreenCTM().inverse());return {x:clamp(p.x,L,R),y:clamp(p.y,T,B)}}
  [h1,h2].forEach((h,i)=>{h.addEventListener('pointerdown',e=>{active=i;e.preventDefault();h.setPointerCapture(e.pointerId);h.style.cursor='grabbing'});h.addEventListener('pointermove',e=>{if(active!==i)return;const p=pointerPos(e);if(i===0)a=p;else b=p;if(Math.abs(b.x-a.x)<35){if(i===0)a.x=b.x-35;else b.x=a.x+35}update()});h.addEventListener('pointerup',()=>{active=null;h.style.cursor='grab'});h.addEventListener('pointercancel',()=>{active=null;h.style.cursor='grab'})});
  update();
})();
</script>
"""
components.html(interactive_line_html, height=510, scrolling=False)

st.caption("The intercept may not have a useful practical interpretation if X = 0 is scientifically meaningless or outside the observed range.")

st.header("7. Positive, negative and zero slopes")
cols = st.columns(3)
for col, (name, slope, desc) in zip(cols, [
    ("Positive slope", 1.5, "As X increases, estimated $\\hat{Y}$ increases."),
    ("Negative slope", -1.0, "As X increases, estimated $\\hat{Y}$ decreases."),
    ("Zero slope", 0.0, "The fitted line is horizontal."),
]):
    with col:
        st.markdown(f"**{name}**")
        st.latex(r"\hat{Y} = 3 " + ("+" if slope >= 0 else "-") + f"{abs(slope):g}X")
        x = np.arange(5)
        fig, ax = plt.subplots(figsize=(3.2, 2.2))
        ax.plot(x, 3 + slope*x, marker="o")
        ax.set_xlabel("X")
        ax.set_ylabel("Predicted response")
        ax.grid(alpha=0.25)
        st.pyplot(fig)
        plt.close(fig)
        st.caption(desc)

st.header("8. Using a regression equation")
st.markdown("Suppose an illustrative fitted equation is:")
st.latex(r"\hat{Y} = 10 + 2X")
st.write("If X = 3, then $\\hat{Y}$ = 10 + 2(3) = 16. The estimated response is 16 units; an individual observed response is not guaranteed to equal 16.")
x_value = st.number_input("Enter a value of X", min_value=0.0, max_value=20.0, value=3.0, step=0.5)
st.metric("Estimated response", f"{10 + 2*x_value:.2f}", help="Calculated using the illustrative equation $\\hat{Y}$ = 10 + 2X.")
st.caption("This is substitution into a given equation. Lecture 8 will show how to calculate the equation from data.")

st.header("9. Check your understanding")
questions = [
    ("In regression of Y on X, which variable is used to estimate the other?", ["Y estimates X", "X estimates Y", "Neither", "Both are always estimated together"], 1, "X is the predictor and Y is the response."),
    ("In $\\hat{Y}$ = b₀ + b₁X, what does b₁ represent?", ["Sample size", "Correlation coefficient", "Slope", "Predicted value when X is 1"], 2, "b₁ is the slope: expected change in $\\hat{Y}$ for a one-unit increase in X."),
    ("If the slope is negative, what happens to estimated $\\hat{Y}$ as X increases?", ["It tends to decrease", "It tends to increase", "It remains constant", "It becomes zero"], 0, "A negative slope describes a downward trend."),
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
- The equation is **$\\hat{Y}$ = b₀ + b₁X**.
- The intercept is estimated $\\hat{Y}$ at X = 0.
- The slope is the expected change in estimated $\\hat{Y}$ for a one-unit increase in X.
- Regression supports estimation but does not automatically establish causation.
""")
st.success("Next: Lecture 8 – Least Squares Method. We will compare candidate lines and investigate why the line that minimises the sum of squared residuals is selected.")
