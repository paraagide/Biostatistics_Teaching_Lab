import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Lecture 8 | Least Squares Method", page_icon="📐", layout="wide")
st.title("📐 Lecture 8: Least Squares Method – Deriving the Regression Equation")
st.caption("BP801T – Biostatistics and Research Methodology | Unit II")

st.markdown("""
### Learning objectives
By the end of this lecture, you should be able to:
1. Calculate predicted values (ŷ) and residuals for a proposed straight line.
2. Explain why positive and negative residuals can cancel when simply added.
3. Calculate the sum of squared residuals (SSR) for a proposed line.
4. Explain how the least-squares (LS) line is selected.
5. Calculate the slope and intercept of the LS regression line.
6. Verify a regression equation using a new dataset.
""")
st.info("Connection with Lecture 7: you explored how a line can represent the relationship between X and Y. In this lecture, you will compare lines using their residuals and discover how the least-squares line is obtained.")

# -------------------- Core calculations --------------------
def regression_stats(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 2 or np.ptp(x) == 0:
        raise ValueError("At least two observations with more than one distinct X value are required.")
    b1 = float(np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2))
    b0 = float(y.mean() - b1 * x.mean())
    return b0, b1


def residual_table(x, y, b0, b1):
    yhat = b0 + b1 * np.asarray(x, dtype=float)
    residual = np.asarray(y, dtype=float) - yhat
    return pd.DataFrame({
        "X": np.asarray(x, dtype=float),
        "Observed Y": np.asarray(y, dtype=float),
        "Predicted ŷ": yhat,
        "Residual e = Y − ŷ": residual,
        "Residual²": residual ** 2,
    })


def interactive_line(data, key, fitted=None, height=650):
    """Self-contained draggable-line SVG. The JS calculates the live residual table."""
    xs = data["X"].astype(float).tolist()
    ys = data["Y"].astype(float).tolist()
    xmin_data, xmax_data = min(xs), max(xs)
    xspan = xmax_data - xmin_data
    if xspan == 0:
        st.warning("The graph needs at least two distinct X values.")
        return
    xpad = max(xspan * 0.18, max(abs(xmin_data), abs(xmax_data), 1.0) * 0.01, 0.01)
    ymin_data, ymax_data = min(ys), max(ys)
    yspan = max(ymax_data - ymin_data, max(abs(ymin_data), abs(ymax_data), 1.0) * 0.02, 0.01)
    ypad = max(yspan * 0.25, max(abs(ymin_data), abs(ymax_data), 1.0) * 0.01, 0.01)
    xmin, xmax = xmin_data - xpad, xmax_data + xpad
    ymin, ymax = ymin_data - ypad, ymax_data + ypad
    if fitted is None:
        initial_b0 = float(np.mean(ys) - (np.ptp(ys) / max(np.ptp(xs), 1e-6)) * np.mean(xs))
        initial_b1 = float(np.ptp(ys) / max(np.ptp(xs), 1e-6))
    else:
        initial_b0, initial_b1 = fitted
    # Endpoints are placed at the graph's horizontal limits.
    initial = [xmin, initial_b0 + initial_b1 * xmin, xmax, initial_b0 + initial_b1 * xmax]
    payload = {"points": list(zip(xs, ys)), "bounds": [xmin, xmax, ymin, ymax], "initial": initial,
               "fixed": fitted is not None}
    import json
    config = json.dumps(payload)
    html = r'''<!doctype html><html><head><meta charset="utf-8"><style>
    body{font-family:Arial,sans-serif;margin:0;color:#202124}.wrap{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-start}.plot{flex:1 1 420px;min-width:280px}.side{flex:1 1 330px;min-width:280px}.legend{font-size:12px;margin:4px 0 8px}.legend span{margin-right:12px}.eq{font-size:19px;font-weight:700;color:#1d4ed8;margin-top:8px}.coef{font-size:13px;margin-top:4px}.tablewrap{overflow:auto;max-height:410px}table{border-collapse:collapse;width:100%;font-size:12px;text-align:right}th,td{padding:6px 5px;border:1px solid #cbd5e1;white-space:nowrap}th{background:#eef2ff;position:sticky;top:0}tfoot{font-weight:bold;background:#f1f5f9}.note{font-size:12px;color:#555;margin-top:8px}svg{width:100%;border:1px solid #ddd;border-radius:9px;background:white;touch-action:none}.handle{fill:#2563eb;stroke:white;stroke-width:3;cursor:grab}.res{stroke:#0f766e;stroke-width:2.5;stroke-dasharray:5 3}
    </style></head><body><div class="wrap"><div class="plot"><div class="legend"><span style="color:#dc2626">● Observed points</span><span style="color:#2563eb">━ Proposed line</span><span style="color:#0f766e">┆ Residuals</span></div>
    <svg id="g" viewBox="0 0 760 430"><g id="grid" stroke="#e5e7eb"/><g id="axis" stroke="#333" stroke-width="1.5"/><g id="ticks" fill="#333" font-size="12"/><text x="380" y="418" text-anchor="middle" font-size="14">Independent variable (X)</text><text x="17" y="205" text-anchor="middle" font-size="14" transform="rotate(-90 17 205)">Dependent variable (Y)</text><g id="resids"/><g id="pts"/><line id="line" stroke="#2563eb" stroke-width="4" stroke-linecap="round"/><circle id="h0" r="10" class="handle"/><circle id="h1" r="10" class="handle"/></svg>
    <div class="eq" id="eq"></div><div class="coef" id="coef"></div><div class="note" id="hint"></div></div>
    <div class="side"><b>Predicted values and residual calculations</b><div class="tablewrap"><table><thead><tr><th>X</th><th>Y</th><th>ŷ</th><th>e = Y−ŷ</th><th>e²</th></tr></thead><tbody id="body"></tbody><tfoot id="foot"></tfoot></table></div><div class="note">Residual = observed Y − predicted ŷ. The signed residuals may cancel. Squared residuals are non-negative and measure the total squared vertical discrepancy.</div></div></div>
    <script>
    const D=__CONFIG__, svg=document.getElementById('g'), NS='http://www.w3.org/2000/svg';
    const [xmin,xmax]=D.bounds; let [ymin,ymax]=D.bounds.slice(2);
    const L=65,R=735,T=25,B=385;
    const sx=x=>L+(x-xmin)/(xmax-xmin)*(R-L), sy=y=>B-(y-ymin)/(ymax-ymin)*(B-T);
    const dx=x=>xmin+(x-L)/(R-L)*(xmax-xmin), dy=y=>ymin+(B-y)/(B-T)*(ymax-ymin);
    const yValues=D.points.map(p=>p[1]);
    function nice(v){if(!Number.isFinite(v))return 1;const raw=Math.abs(v);if(raw===0)return 0.01;const power=Math.pow(10,Math.floor(Math.log10(raw)));const q=raw/power;return (q<=1?1:q<=2?2:q<=5?5:10)*power;}
    function tick(v,step){const decimals=Math.max(0,Math.min(6,Math.ceil(-Math.log10(step))+1));return Number(v.toFixed(decimals)).toString();}
    function setScale(a,b){const vals=[...yValues,a+b*xmin,a+b*xmax];let lo=Math.min(...vals),hi=Math.max(...vals);let span=hi-lo;if(span<1e-9)span=Math.max(Math.abs(hi)*0.2,1);const pad=span*0.16;ymin=lo-pad;ymax=hi+pad;}
    function drawAxes(){const grid=document.getElementById('grid'),ticks=document.getElementById('ticks');grid.innerHTML='';ticks.innerHTML='';
      const xstep=nice((xmax-xmin)/5),ystep=nice((ymax-ymin)/5);
      for(let x=Math.ceil(xmin/xstep)*xstep;x<=xmax+1e-9;x+=xstep){const X=sx(x);grid.insertAdjacentHTML('beforeend',`<line x1="${X}" y1="${T}" x2="${X}" y2="${B}"/>`);ticks.insertAdjacentHTML('beforeend',`<text x="${X}" y="${B+19}" text-anchor="middle">${tick(x,xstep)}</text>`)}
      for(let y=Math.ceil(ymin/ystep)*ystep;y<=ymax+1e-9;y+=ystep){const Y=sy(y);grid.insertAdjacentHTML('beforeend',`<line x1="${L}" y1="${Y}" x2="${R}" y2="${Y}"/>`);ticks.insertAdjacentHTML('beforeend',`<text x="${L-10}" y="${Y+4}" text-anchor="end">${tick(y,ystep)}</text>`)}
      document.getElementById('axis').innerHTML=`<line x1="${L}" y1="${T}" x2="${L}" y2="${B}"/><line x1="${L}" y1="${B}" x2="${R}" y2="${B}"/>`;
    }
    const grid=document.getElementById('grid'),ticks=document.getElementById('ticks');
    drawAxes();
    D.points.forEach(([x,y])=>{let c=document.createElementNS(NS,'circle');c.setAttribute('cx',sx(x));c.setAttribute('cy',sy(y));c.setAttribute('r',6.5);c.setAttribute('fill','#dc2626');c.setAttribute('stroke','white');c.setAttribute('stroke-width',2);document.getElementById('pts').appendChild(c)});
    let lineData={x0:D.initial[0],y0:D.initial[1],x1:D.initial[2],y1:D.initial[3]};
    let p0={x:sx(lineData.x0),y:sy(lineData.y0)},p1={x:sx(lineData.x1),y:sy(lineData.y1)};
    const line=document.getElementById('line'),h0=document.getElementById('h0'),h1=document.getElementById('h1');
    function f(v){return (Math.abs(v)<0.0005?0:v).toFixed(3)};
    function update(){
      const b=(lineData.y1-lineData.y0)/(lineData.x1-lineData.x0),a=lineData.y0-b*lineData.x0;
      setScale(a,b);drawAxes();
      p0={x:sx(lineData.x0),y:sy(lineData.y0)};p1={x:sx(lineData.x1),y:sy(lineData.y1)};
      h0.setAttribute('cx',p0.x);h0.setAttribute('cy',p0.y);h1.setAttribute('cx',p1.x);h1.setAttribute('cy',p1.y);line.setAttribute('x1',sx(xmin));line.setAttribute('y1',sy(a+b*xmin));line.setAttribute('x2',sx(xmax));line.setAttribute('y2',sy(a+b*xmax));
      document.getElementById('pts').innerHTML='';D.points.forEach(([x,y])=>{let c=document.createElementNS(NS,'circle');c.setAttribute('cx',sx(x));c.setAttribute('cy',sy(y));c.setAttribute('r',6.5);c.setAttribute('fill','#dc2626');c.setAttribute('stroke','white');c.setAttribute('stroke-width',2);document.getElementById('pts').appendChild(c)});
      document.getElementById('eq').textContent='ŷ = '+f(a)+' '+(b<0?'−':'+')+' '+f(Math.abs(b))+'X';document.getElementById('coef').textContent='Intercept (a) = '+f(a)+'   |   Slope (b) = '+f(b);
      const body=document.getElementById('body'),res=document.getElementById('resids');body.innerHTML='';res.innerHTML='';let sumE=0,sumSq=0;
      D.points.forEach(([x,y])=>{let yh=a+b*x,e=y-yh,sq=e*e;sumE+=e;sumSq+=sq;let seg=document.createElementNS(NS,'line');seg.setAttribute('x1',sx(x));seg.setAttribute('x2',sx(x));seg.setAttribute('y1',sy(y));seg.setAttribute('y2',sy(yh));seg.setAttribute('class','res');res.appendChild(seg);let tr=document.createElement('tr');[x,y,yh,e,sq].forEach(v=>{let td=document.createElement('td');td.textContent=typeof v==='number'?f(v):v;tr.appendChild(td)});body.appendChild(tr)});
      document.getElementById('foot').innerHTML=`<tr><td colspan="3">Σe</td><td>${f(sumE)}</td><td></td></tr><tr><td colspan="4">Σe²</td><td>${f(sumSq)}</td></tr>`;
    }
    let active=null;function pos(e){let q=svg.createSVGPoint();q.x=e.clientX;q.y=e.clientY;let p=q.matrixTransform(svg.getScreenCTM().inverse());return {x:Math.max(L,Math.min(R,p.x)),y:Math.max(T,Math.min(B,p.y))}}
    [h0,h1].forEach((h,i)=>{if(D.fixed){h.style.display='none';return}h.addEventListener('pointerdown',e=>{active=i;h.setPointerCapture(e.pointerId);e.preventDefault()});h.addEventListener('pointermove',e=>{if(active!==i)return;let p=pos(e);const px=dx(p.x),py=dy(p.y);if(i===0){lineData.x0=px;lineData.y0=py}else{lineData.x1=px;lineData.y1=py}if(Math.abs(lineData.x1-lineData.x0)<0.05){if(i===0)lineData.x0=lineData.x1-0.05;else lineData.x1=lineData.x0+0.05}update()});h.addEventListener('pointerup',()=>active=null);h.addEventListener('pointercancel',()=>active=null)});
    document.getElementById('hint').textContent=D.fixed?'Least-squares line: the coefficients are calculated from the entered observations.':'Drag either blue endpoint to change the proposed line. Watch the coefficients, predicted values, residuals and sums update.';update();
    </script></body></html>'''.replace("__CONFIG__", config)
    components.html(html, height=height, scrolling=False)


# -------------------- Part 1: manual line and residuals --------------------
st.header("1. Enter observations and explore a proposed line")
st.write("Choose the number of observations, then enter the independent variable (X) and dependent variable (Y). The graph and residual calculations will use the values in this table.")
if "lecture8_n" not in st.session_state:
    st.session_state.lecture8_n = 5
n = st.number_input("Number of observations", min_value=3, max_value=20, value=st.session_state.lecture8_n, step=1, key="lecture8_n_input")

# Keep the editable data table stable while allowing the requested row count.
if "lecture8_custom_data" not in st.session_state or len(st.session_state.lecture8_custom_data) != int(n):
    default_x = [1.0, 2.0, 3.0, 4.0, 5.0]
    default_y = [2.0, 3.0, 5.0, 4.0, 6.0]
    xx = (default_x + [float(i) for i in range(6, int(n) + 1)])[:int(n)]
    yy = (default_y + [float(i) for i in range(6, int(n) + 1)])[:int(n)]
    # Explicit float dtype is essential: otherwise pandas/Streamlit may infer
    # integer columns from the starter values and truncate decimal entries.
    st.session_state.lecture8_custom_data = pd.DataFrame(
        {"X": np.asarray(xx, dtype=float), "Y": np.asarray(yy, dtype=float)},
        dtype="float64",
    )

# Upgrade any older session-state table created with integer columns.
# A new widget key also prevents Streamlit from reusing stale integer editor state.
st.session_state.lecture8_custom_data = st.session_state.lecture8_custom_data.astype({"X": "float64", "Y": "float64"})

edited = st.data_editor(
    st.session_state.lecture8_custom_data,
    num_rows="fixed",
    use_container_width=True,
    key="lecture8_editor_decimal2",
    column_config={
        "X": st.column_config.NumberColumn(
            "Independent variable (X)", required=True, step=0.01, format="%.2f"
        ),
        "Y": st.column_config.NumberColumn(
            "Dependent variable (Y)", required=True, step=0.01, format="%.2f"
        ),
    },
)
# Explicitly preserve decimal values before sending data to the graph/calculations.
edited = edited.astype({"X": "float64", "Y": "float64"})
st.session_state.lecture8_custom_data = edited.copy()

valid = edited[["X", "Y"]].notna().all().all() and len(edited) >= 3 and edited["X"].nunique() >= 2
if not valid:
    st.warning("Enter numeric X and Y values for every row. X must contain at least two distinct values.")
else:
    st.subheader("Drag a line and observe the residuals")
    st.caption("The blue line is a student-selected proposed line. The axes automatically rescale vertically to include the observed points and the full proposed line, even when you drag it to a steep position. X and Y accept values to two decimal places; the graph plots their actual decimal values.")
    interactive_line(edited[["X", "Y"]].astype(float), "manual_line", height=660)

st.markdown("### What do the sums tell us?")
st.markdown("- **Sum of residuals, Σe:** positive and negative residuals can cancel each other. Therefore, this is not a reliable measure of total discrepancy for comparing lines.\n- **Sum of squared residuals, Σe²:** squaring removes negative signs and gives greater weight to larger residuals. The least-squares method chooses the line that makes this total as small as possible.")

st.header("2. Ask the app to calculate the least-squares line")
st.write("Click the button only after experimenting with the draggable line. The app will now calculate the least-squares coefficients from the same observations and display the fitted line and its residual calculations.")
if st.button("Calculate and show the least-squares line", type="primary", disabled=not valid, key="lecture8_calculate_ls"):
    b0, b1 = regression_stats(edited["X"], edited["Y"])
    st.session_state.lecture8_ls = {"data": edited[["X", "Y"]].copy(), "b0": b0, "b1": b1}

if "lecture8_ls" in st.session_state:
    saved = st.session_state.lecture8_ls
    if not saved["data"].equals(edited[["X", "Y"]]):
        st.info("The data have changed since the last LS calculation. Click the button again to calculate the updated line.")
    else:
        b0, b1 = saved["b0"], saved["b1"]
        st.success("Least-squares regression line calculated.")
        st.latex(r"\hat{Y} = a + bX")
        c1, c2 = st.columns(2)
        c1.metric("Intercept (a)", f"{b0:.4f}")
        c2.metric("Slope (b)", f"{b1:.4f}")
        st.markdown("**Least-squares fitted line:**")
        st.latex(rf"\hat{{Y}} = {b0:.4f} {'+' if b1 >= 0 else '-'} {abs(b1):.4f}X")
        st.subheader("Least-squares line, predicted values and residuals")
        interactive_line(saved["data"], "ls_line", fitted=(b0, b1), height=660)
        ls_table = residual_table(saved["data"]["X"], saved["data"]["Y"], b0, b1)
        st.markdown("**Numerical summary for the least-squares line**")
        st.dataframe(ls_table.round(4), hide_index=True, use_container_width=True)
        st.metric("Sum of squared residuals (Σe²)", f"{ls_table['Residual²'].sum():.6f}")
        st.caption("For an ordinary least-squares line with an intercept, the sum of signed residuals is zero apart from rounding error. The quantity minimised is the sum of squared residuals, not the sum of residuals.")

st.header("3. Formulae for the least-squares regression coefficients")
st.markdown("For regression of Y on X, the least-squares line is written as:")
st.latex(r"\hat{Y} = a + bX")
st.markdown("The slope (regression coefficient) is:")
st.latex(r"b = \frac{\sum (X_i-\bar{X})(Y_i-\bar{Y})}{\sum (X_i-\bar{X})^2}")
st.markdown("An equivalent computational expression is:")
st.latex(r"b = \frac{n\sum X_iY_i-(\sum X_i)(\sum Y_i)}{n\sum X_i^2-(\sum X_i)^2}")
st.markdown("The intercept is:")
st.latex(r"a = \bar{Y}-b\bar{X}")
st.info("Here, a is the intercept and b is the slope. Some textbooks use b₀ and b₁ respectively. The notation differs, but the fitted equation is the same.")

with st.expander("Curious to see the derivation? Deriving the least-squares coefficients"):
    st.markdown("We choose a and b so that the sum of squared residuals is minimum. For each observation, the residual is:")
    st.latex(r"e_i=Y_i-(a+bX_i)")
    st.markdown("The quantity to be minimised is:")
    st.latex(r"S=\sum_{i=1}^{n}[Y_i-a-bX_i]^2")
    st.markdown("Differentiate with respect to a and b, and set both partial derivatives equal to zero:")
    st.latex(r"\frac{\partial S}{\partial a}=-2\sum(Y_i-a-bX_i)=0")
    st.latex(r"\frac{\partial S}{\partial b}=-2\sum X_i(Y_i-a-bX_i)=0")
    st.markdown("Rearranging gives the two normal equations:")
    st.latex(r"\sum Y_i=na+b\sum X_i")
    st.latex(r"\sum X_iY_i=a\sum X_i+b\sum X_i^2")
    st.markdown("Solving these simultaneous equations gives the slope and intercept:")
    st.latex(r"b=\frac{n\sum X_iY_i-(\sum X_i)(\sum Y_i)}{n\sum X_i^2-(\sum X_i)^2}")
    st.latex(r"a=\bar{Y}-b\bar{X}")
    st.success("The least-squares line is the line for which the sum of squared vertical residuals is minimum. This derivation assumes a straight-line model with an intercept and non-zero variation in X.")

# -------------------- Part 2: dataset practice --------------------
st.header("4. Practice: calculate a and b for pharmaceutical and health datasets")
st.write("Choose a context and the number of observations. First calculate the regression coefficients yourself, then enter your answers and check them against the app.")
datasets = {
    "Time (months) vs drug content (%)": pd.DataFrame({"X": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], "Y": [99.8, 99.1, 98.7, 98.0, 97.6, 96.8, 96.5, 95.7, 95.4, 94.6]}),
    "Tablet weight (mg) vs drug content (mg)": pd.DataFrame({"X": [98, 99, 100, 101, 102, 103, 104, 105, 106, 107], "Y": [9.72, 9.81, 9.89, 10.02, 10.08, 10.16, 10.21, 10.31, 10.39, 10.48]}),
    "Age (years) vs systolic blood pressure (mmHg)": pd.DataFrame({"X": [25, 30, 35, 40, 45, 50, 55, 60, 65, 70], "Y": [112, 116, 119, 121, 126, 130, 133, 137, 141, 145]}),
    "Binder quantity (%) vs tablet hardness (N)": pd.DataFrame({"X": [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5], "Y": [42, 48, 51, 57, 61, 65, 70, 73, 79, 82]}),
    "Disintegrant quantity (%) vs disintegration time (min)": pd.DataFrame({"X": [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5], "Y": [18.5, 16.9, 15.8, 14.2, 12.9, 11.8, 10.1, 9.2, 7.8, 6.7]}),
}
context = st.selectbox("Select a dataset", list(datasets.keys()), key="lecture8_dataset_choice")
practice_n = st.slider("Number of observations to use", min_value=3, max_value=10, value=6, key="lecture8_practice_n")
practice = datasets[context].iloc[:practice_n].copy().reset_index(drop=True)
st.dataframe(practice, hide_index=True, use_container_width=True)
with st.expander("View the scatter plot before calculating"):
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.scatter(practice["X"], practice["Y"], s=65)
    ax.set_xlabel("Independent variable (X)")
    ax.set_ylabel("Dependent variable (Y)")
    ax.set_title(context)
    ax.grid(alpha=0.25)
    st.pyplot(fig)
    plt.close(fig)

st.markdown("**Your calculation:** calculate the slope b and intercept a using the formulae above. Then enter your values below.")
ca, cb = st.columns(2)
with ca:
    student_a = st.number_input("Your calculated intercept (a)", value=0.0, step=0.01, format="%.4f", key="lecture8_student_a")
with cb:
    student_b = st.number_input("Your calculated slope (b)", value=0.0, step=0.01, format="%.4f", key="lecture8_student_b")
if st.button("Check my regression equation", key="lecture8_check_answer"):
    correct_a, correct_b = regression_stats(practice["X"], practice["Y"])
    a_ok = np.isclose(student_a, correct_a, atol=0.02)
    b_ok = np.isclose(student_b, correct_b, atol=0.02)
    if a_ok and b_ok:
        st.success("Excellent! Both the intercept and slope are correct within the accepted rounding tolerance.")
    else:
        st.warning("Not quite. Check your calculations, particularly the denominator in the slope formula and the use of the means in the intercept formula.")
    st.write(f"Correct intercept a = **{correct_a:.4f}**; correct slope b = **{correct_b:.4f}**.")
    st.latex(rf"\hat{{Y}} = {correct_a:.4f} {'+' if correct_b >= 0 else '-'} {abs(correct_b):.4f}X")
    check_table = residual_table(practice["X"], practice["Y"], correct_a, correct_b)
    st.dataframe(check_table.round(4), hide_index=True, use_container_width=True)
    st.metric("Minimum sum of squared residuals", f"{check_table['Residual²'].sum():.6f}")

if st.button("Clear practice and choose a new dataset", key="lecture8_clear_practice"):
    for k in ["lecture8_dataset_choice", "lecture8_practice_n", "lecture8_student_a", "lecture8_student_b"]:
        st.session_state.pop(k, None)
    st.rerun()

st.header("5. Key takeaways")
st.markdown("""
- A residual is the vertical difference between an observed Y and its predicted value ŷ.
- The sum of signed residuals can be zero even when the line is not a good fit.
- The least-squares method minimises the sum of squared residuals, Σe².
- For a simple linear regression with an intercept, the least-squares line is ŷ = a + bX.
- The slope describes the expected change in predicted Y for a one-unit increase in X; the intercept is the predicted Y when X = 0.
""")
st.info("Next lecture: interpreting the regression equation, making predictions, understanding the limitations of extrapolation, and applying regression to pharmaceutical and health-science questions.")
