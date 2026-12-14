import random
import streamlit as st

st.set_page_config(page_title="Biostatistics | Lecture 1", page_icon="📊", layout="wide")

# ----------------------------- Content banks -----------------------------
VARIABLES = [
    ("Patient sex recorded at enrolment", "Categorical", "Nominal"),
    ("Blood group", "Categorical", "Nominal"),
    ("Type of dosage form dispensed", "Categorical", "Nominal"),
    ("Brand of paracetamol tablet", "Categorical", "Nominal"),
    ("Route of administration", "Categorical", "Nominal"),
    ("Presence or absence of an adverse drug reaction", "Categorical", "Nominal"),
    ("Smoking status (never, former, current)", "Categorical", "Nominal"),
    ("Department in which a patient is admitted", "Categorical", "Nominal"),
    ("Marital status", "Categorical", "Nominal"),
    ("Microorganism species isolated", "Categorical", "Nominal"),
    ("Pain severity (mild, moderate, severe)", "Categorical", "Ordinal"),
    ("Dissolution result category (poor, acceptable, excellent)", "Categorical", "Ordinal"),
    ("Cancer stage (I, II, III, IV)", "Categorical", "Ordinal"),
    ("WHO performance status grade", "Categorical", "Ordinal"),
    ("Adverse event severity (mild, moderate, severe)", "Categorical", "Ordinal"),
    ("Likert response to medication satisfaction", "Categorical", "Ordinal"),
    ("Wound-healing category (poor to excellent)", "Categorical", "Ordinal"),
    ("Disease severity grade", "Categorical", "Ordinal"),
    ("New York Heart Association functional class", "Categorical", "Ordinal"),
    ("Tablet friability rating (low, medium, high)", "Categorical", "Ordinal"),
    ("Number of tablets rejected in a batch", "Numerical", "Ratio"),
    ("Number of adverse drug reactions reported", "Numerical", "Ratio"),
    ("Number of hospital visits in a month", "Numerical", "Ratio"),
    ("Number of colonies on an agar plate", "Numerical", "Ratio"),
    ("Number of doses missed by a patient", "Numerical", "Ratio"),
    ("Number of patients enrolled in a trial", "Numerical", "Ratio"),
    ("Number of tablets in a blister pack", "Numerical", "Ratio"),
    ("Number of prescription errors detected", "Numerical", "Ratio"),
    ("Number of damaged vials", "Numerical", "Ratio"),
    ("Number of drugs prescribed to a patient", "Numerical", "Ratio"),
    ("Body weight in kilograms", "Numerical", "Ratio"),
    ("Height in centimetres", "Numerical", "Ratio"),
    ("Serum glucose concentration", "Numerical", "Ratio"),
    ("Plasma drug concentration", "Numerical", "Ratio"),
    ("Time taken for tablet disintegration", "Numerical", "Ratio"),
    ("Dissolution percentage", "Numerical", "Ratio"),
    ("Systolic blood pressure", "Numerical", "Ratio"),
    ("Body temperature in degrees Celsius", "Numerical", "Interval"),
    ("Calendar year of admission", "Numerical", "Interval"),
    ("IQ score", "Numerical", "Interval"),
    ("pH of a formulation", "Numerical", "Interval"),
    ("Temperature in degrees Fahrenheit", "Numerical", "Interval"),
    ("Age in completed years", "Numerical", "Ratio"),
    ("Dose administered in milligrams", "Numerical", "Ratio"),
    ("Heart rate in beats per minute", "Numerical", "Ratio"),
    ("Length of hospital stay in days", "Numerical", "Ratio"),
    ("Tablet hardness in newtons", "Numerical", "Ratio"),
    ("Particle size in micrometres", "Numerical", "Ratio"),
]

SCALE_DATA = [
    # 12 nominal
    ("Blood group: A, B, AB, O", "Nominal", "Categories are names; there is no inherent order."),
    ("Dosage form: tablet, capsule, syrup", "Nominal", "Categories are labels without ranking."),
    ("Route: oral, topical, intravenous", "Nominal", "The categories cannot be ranked numerically."),
    ("Microbial species: E. coli, S. aureus, etc.", "Nominal", "Species are distinct labels."),
    ("Adverse reaction present: yes/no", "Nominal", "Binary categories with no magnitude or order."),
    ("Hospital ward: medicine, surgery, ICU", "Nominal", "Ward names are categories."),
    ("Manufacturer name", "Nominal", "Brand/manufacturer names have no order."),
    ("Blood sample type: serum or plasma", "Nominal", "Two unordered categories."),
    ("Allergy status: allergic/not allergic", "Nominal", "Binary unordered classification."),
    ("Type of clinical study: cohort, case-control, trial", "Nominal", "Study types are labels."),
    ("Packaging material: PVC, HDPE, glass", "Nominal", "Material categories have no inherent rank."),
    ("Gender category as recorded in a study", "Nominal", "Categories are labels, not quantities."),
    # 12 ordinal
    ("Pain rating: none, mild, moderate, severe", "Ordinal", "There is a meaningful order, but gaps are not known to be equal."),
    ("Disease stage: I, II, III, IV", "Ordinal", "Stages have an order; differences are not equal units."),
    ("Likert response: strongly disagree to strongly agree", "Ordinal", "Ordered responses, but intervals are not assured equal."),
    ("Adverse event severity: mild, moderate, severe", "Ordinal", "Severity is ranked."),
    ("Dissolution rating: poor, fair, good, excellent", "Ordinal", "Quality categories are ordered."),
    ("Wound healing: none, partial, complete", "Ordinal", "Progress categories have a natural order."),
    ("NYHA class I, II, III, IV", "Ordinal", "Functional limitation increases by class."),
    ("Tumour grade: 1, 2, 3", "Ordinal", "Grades are ordered categories."),
    ("Patient satisfaction: low, medium, high", "Ordinal", "The levels are ranked."),
    ("Tablet appearance score: unacceptable to excellent", "Ordinal", "Ordered quality ratings."),
    ("Nursing triage: non-urgent to emergency", "Ordinal", "Urgency categories have a ranking."),
    ("Socioeconomic category: low, middle, high", "Ordinal", "Ordered groups; distances are not equal."),
    # 12 interval
    ("Temperature in °C: 20, 25, 30", "Interval", "Differences are meaningful; 0°C is not absence of temperature."),
    ("Temperature in °F", "Interval", "Equal intervals, but zero is arbitrary."),
    ("IQ score", "Interval", "Score differences are interpretable; zero is not absence of intelligence."),
    ("Calendar year: 2020, 2021, 2022", "Interval", "Year differences are meaningful; year zero is arbitrary."),
    ("pH value", "Interval", "Differences on the pH scale are meaningful; zero is not a true absence."),
    ("Standardised z-score", "Interval", "Equal units around an arbitrary zero."),
    ("T-score in psychometric testing", "Interval", "Equal score units; zero is not a true absence."),
    ("Temperature change measured on Celsius scale", "Interval", "Differences can be compared; ratios are not meaningful."),
    ("Calendar date coded as year number", "Interval", "The origin is conventional."),
    ("Some standardised examination scores", "Interval", "Equal score differences, without a true zero."),
    ("Time of day on a 24-hour clock", "Interval", "Differences are meaningful, but zero is a reference point and the scale wraps."),
    ("Altitude relative to sea level", "Interval", "Zero is a reference level; values can be below zero."),
    # 12 ratio
    ("Body weight in kg", "Ratio", "True zero means no weight; 10 kg is twice 5 kg."),
    ("Height in cm", "Ratio", "True zero and meaningful ratios."),
    ("Drug dose in mg", "Ratio", "Zero means no drug administered."),
    ("Plasma drug concentration", "Ratio", "Zero means no measured drug; ratios are meaningful."),
    ("Number of tablets dispensed", "Ratio", "A count with a true zero."),
    ("Time to disintegration in seconds", "Ratio", "Zero means no elapsed time; ratios are meaningful."),
    ("Heart rate in beats/min", "Ratio", "A true zero and meaningful ratios."),
    ("Length of hospital stay in days", "Ratio", "Zero days means no stay."),
    ("Number of colonies counted", "Ratio", "A count with a true zero."),
    ("Dissolution amount in mg", "Ratio", "Zero means none dissolved."),
    ("Particle diameter in micrometres", "Ratio", "A true zero and meaningful ratios."),
    ("Urine volume in mL", "Ratio", "Zero means no volume."),
]

def init_state():
    defaults = {
        "var_item": None, "var_answer": None, "var_checked": False,
        "scale_item": None, "scale_answer": None, "scale_checked": False,
        "data_item": None, "data_answer": None, "data_checked": False,
        "var_score": 0, "scale_score": 0, "data_score": 0,
        "var_attempted": 0, "scale_attempted": 0, "data_attempted": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()

def new_question(kind):
    if kind == "var":
        st.session_state.var_item = random.choice(VARIABLES)
        st.session_state.var_answer = None
        st.session_state.var_checked = False
    elif kind == "scale":
        st.session_state.scale_item = random.choice(SCALE_DATA)
        st.session_state.scale_answer = None
        st.session_state.scale_checked = False
    else:
        st.session_state.data_item = random.choice(SCALE_DATA)
        st.session_state.data_answer = None
        st.session_state.data_checked = False

st.title("📊 Biostatistics Teaching Lab")
st.subheader("Lecture 1 · Introduction to Statistics and Biostatistics")
st.caption("B.Pharm | Interactive lesson and self-assessment")

st.info("Learning outcomes: define statistics and biostatistics; distinguish variables and their types; identify measurement scales; distinguish data and sources; and explain descriptive and inferential statistics.")

tabs = st.tabs(["1. Definitions", "2. Variables", "3. Scales of measurement", "4. Data and sources", "5. Types of statistics"])

with tabs[0]:
    st.header("Statistics and Biostatistics")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Statistics")
        st.write("Statistics is the science of collecting, organising, presenting, analysing and interpreting data to support understanding and decision-making.")
        st.markdown("**In simple terms:** statistics turns raw observations into useful information.")
    with c2:
        st.markdown("### Biostatistics")
        st.write("Biostatistics is the application of statistical principles and methods to data arising from biology, medicine, pharmacy, public health and related life sciences.")
        st.markdown("**Pharmacy example:** analysing dissolution results from tablets or comparing blood pressure before and after treatment.")
    st.markdown("### Why do pharmacy students need biostatistics?")
    st.write("- To summarise patient, laboratory and formulation data.")
    st.write("- To compare formulations, treatments or manufacturing batches.")
    st.write("- To quantify relationships, variability and uncertainty.")
    st.write("- To draw evidence-based conclusions from samples.")

with tabs[1]:
    st.header("Variables and their types")
    st.write("A **variable** is a characteristic or attribute that can take different values across individuals, samples, products, experiments or observations.")
    st.markdown("### Main classification")
    left, right = st.columns(2)
    with left:
        st.markdown("**Categorical (qualitative) variable**")
        st.write("Places an observation into a group or category.")
        st.write("Examples: blood group, dosage form, route of administration.")
    with right:
        st.markdown("**Numerical (quantitative) variable**")
        st.write("Expresses an amount or count as a number.")
        st.write("Examples: body weight, drug concentration, number of tablets.")
    st.markdown("### Numerical variables: two common types")
    st.write("- **Discrete:** countable values, usually whole-number counts. Example: number of adverse drug reactions.")
    st.write("- **Continuous:** measured values that can, in principle, take any value within a range. Example: body weight or particle size.")
    st.warning("Do not confuse variable type with measurement scale. For example, pain severity is categorical and ordinal; temperature in °C is numerical and interval.")
    st.markdown("### Self-assessment 1 · Identify the variable type")
    if st.session_state.var_item is None:
        new_question("var")
    item = st.session_state.var_item
    st.write("**Classify this variable:**")
    st.markdown(f"### {item[0]}")
    a, b = st.columns(2)
    with a:
        var_kind = st.radio("Variable type", ["Categorical", "Numerical"], key="var_kind")
    with b:
        numeric_sub = st.radio("If numerical, choose subtype", ["Discrete", "Continuous", "Not applicable"], key="numeric_sub")
    if st.button("Check variable answer", key="check_var"):
        correct = item[1]
        subtype_correct = ("Not applicable" if correct == "Categorical" else ("Discrete" if item[0] in [
            "Number of tablets rejected in a batch", "Number of adverse drug reactions reported",
            "Number of hospital visits in a month", "Number of colonies on an agar plate",
            "Number of doses missed by a patient", "Number of patients enrolled in a trial",
            "Number of tablets in a blister pack", "Number of prescription errors detected",
            "Number of damaged vials", "Number of drugs prescribed to a patient"
        ] else "Continuous"))
        ok = var_kind == correct and numeric_sub == subtype_correct
        st.session_state.var_checked = True
        st.session_state.var_attempted += 1
        if ok: st.session_state.var_score += 1
        st.session_state.var_feedback = (ok, correct, subtype_correct)
    if st.session_state.var_checked:
        ok, correct, subtype_correct = st.session_state.var_feedback
        if ok:
            st.success(f"Correct. {correct}; numerical subtype: {subtype_correct}.")
        else:
            st.error(f"Correct classification: {correct}; numerical subtype: {subtype_correct}.")
        st.caption("Discuss why the value is a category, a count, or a measurement.")
    if st.button("Generate another variable", key="next_var"):
        new_question("var")
        st.rerun()
    st.caption(f"Score: {st.session_state.var_score}/{st.session_state.var_attempted} attempted")

with tabs[2]:
    st.header("Scales of measurement")
    st.write("A measurement scale describes what the values mean and which comparisons or mathematical operations are meaningful.")
    scale_rows = [
        ("Nominal", "Categories / names; no natural order.", "Blood group, dosage form, route of administration"),
        ("Ordinal", "Categories with a meaningful order; spacing between levels is not established as equal.", "Pain severity, disease stage, satisfaction rating"),
        ("Interval", "Ordered numerical scale with equal intervals, but no true zero.", "Temperature in °C or °F, IQ score, calendar year"),
        ("Ratio", "Equal intervals and a true zero; ratios are meaningful.", "Weight, dose, concentration, number of tablets"),
    ]
    for name, desc, examples in scale_rows:
        with st.expander(name, expanded=True):
            st.write(desc)
            st.caption("Examples: " + examples)
    st.markdown("### A quick decision pathway")
    st.write("1. Are values labels or categories? If yes, nominal or ordinal.")
    st.write("2. Do categories have a meaningful order? If no, nominal; if yes, ordinal.")
    st.write("3. Are values numerical with equal intervals? If yes, interval or ratio.")
    st.write("4. Does zero mean complete absence of the quantity? If yes, ratio; if no, interval.")
    st.warning("A coded category is not automatically numerical. For example, blood group coded 1, 2, 3 and 4 remains nominal.")
    st.markdown("### Self-assessment 2 · Identify the scale")
    if st.session_state.scale_item is None:
        new_question("scale")
    item = st.session_state.scale_item
    st.write("**Which measurement scale is represented?**")
    st.markdown(f"### {item[0]}")
    st.radio("Choose one", ["Nominal", "Ordinal", "Interval", "Ratio"], key="scale_choice")
    if st.button("Check scale answer", key="check_scale"):
        ok = st.session_state.scale_choice == item[1]
        st.session_state.scale_checked = True
        st.session_state.scale_attempted += 1
        if ok: st.session_state.scale_score += 1
        st.session_state.scale_feedback = (ok, item[1], item[2])
    if st.session_state.scale_checked:
        ok, ans, why = st.session_state.scale_feedback
        if ok:
            st.success(f"Correct — {ans}. {why}")
        else:
            st.error(f"Correct answer: {ans}. {why}")
    if st.button("Generate another scale question", key="next_scale"):
        new_question("scale")
        st.rerun()
    st.caption(f"Score: {st.session_state.scale_score}/{st.session_state.scale_attempted} attempted")
    with st.expander("Instructor note: complete practice bank"):
        st.write(f"{len(SCALE_DATA)} examples are available: 12 each for nominal, ordinal, interval and ratio.")

with tabs[3]:
    st.header("Data and sources of data")
    st.write("**Data** are recorded facts, measurements, counts, observations or responses collected for a purpose. A single recorded value is a datum; a collection of values is data.")
    st.markdown("### Common sources of data in pharmacy and health sciences")
    st.write("- **Primary data:** collected first-hand for the current study, such as measurements made during a dissolution experiment, a questionnaire or a clinical study.")
    st.write("- **Secondary data:** already collected by someone else or for another purpose, such as published studies, hospital records, pharmacovigilance databases or government reports.")
    st.markdown("### Examples")
    st.write("| Source | Example |")
    st.write("|---|---|")
    st.write("| Laboratory experiment | Drug content, hardness, dissolution readings |")
    st.write("| Clinical study | Blood pressure, adverse events, symptom scores |")
    st.write("| Hospital / pharmacy records | Prescriptions, admissions, dispensing records |")
    st.write("| Published / public datasets | Trial reports, surveillance statistics |")
    st.markdown("### Self-assessment 3 · Identify the measurement scale of data")
    if st.session_state.data_item is None:
        new_question("data")
    item = st.session_state.data_item
    st.write("**Classify the data represented by this example:**")
    st.markdown(f"### {item[0]}")
    st.radio("Data type", ["Nominal", "Ordinal", "Interval", "Ratio"], key="data_choice")
    if st.button("Check data answer", key="check_data"):
        ok = st.session_state.data_choice == item[1]
        st.session_state.data_checked = True
        st.session_state.data_attempted += 1
        if ok: st.session_state.data_score += 1
        st.session_state.data_feedback = (ok, item[1], item[2])
    if st.session_state.data_checked:
        ok, ans, why = st.session_state.data_feedback
        if ok:
            st.success(f"Correct — {ans}. {why}")
        else:
            st.error(f"Correct answer: {ans}. {why}")
    if st.button("Generate another data question", key="next_data"):
        new_question("data")
        st.rerun()
    st.caption(f"Score: {st.session_state.data_score}/{st.session_state.data_attempted} attempted")
    with st.expander("Instructor note: data practice bank"):
        st.write(f"{len(SCALE_DATA)} examples are available, with 12 questions per measurement scale.")

with tabs[4]:
    st.header("Types of statistics")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Descriptive statistics")
        st.write("Methods used to organise, summarise and present the data actually observed.")
        st.write("Examples:")
        st.write("- Mean, median and standard deviation of tablet weights in a sampled batch.")
        st.write("- A frequency table of blood groups among enrolled patients.")
        st.write("- A histogram of dissolution results.")
    with c2:
        st.subheader("Inferential statistics")
        st.write("Methods used to use sample data to estimate, test or draw conclusions about a wider population, while accounting for uncertainty.")
        st.write("Examples:")
        st.write("- Use a sample of tablets to estimate the mean weight of the whole batch.")
        st.write("- Test whether two formulations differ in mean drug release.")
        st.write("- Estimate whether a treatment is associated with a change in blood pressure.")
    st.markdown("### Compare the purpose")
    st.write("| Question | Type of statistics |")
    st.write("|---|---|")
    st.write("| What was observed in this sample? | Descriptive |")
    st.write("| What can the sample tell us about the population? | Inferential |")
    st.info("Descriptive and inferential statistics are complementary: first describe the data, then use appropriate inferential methods when the study question requires generalisation.")

st.divider()
st.subheader("Lecture 1 progress")
total_attempted = st.session_state.var_attempted + st.session_state.scale_attempted + st.session_state.data_attempted
total_correct = st.session_state.var_score + st.session_state.scale_score + st.session_state.data_score
m1, m2, m3 = st.columns(3)
m1.metric("Variable classification", f"{st.session_state.var_score}/{st.session_state.var_attempted}")
m2.metric("Scale classification", f"{st.session_state.scale_score}/{st.session_state.scale_attempted}")
m3.metric("Data classification", f"{st.session_state.data_score}/{st.session_state.data_attempted}")
if total_attempted:
    st.progress(total_correct / total_attempted, text=f"Overall practice accuracy: {total_correct}/{total_attempted}")
else:
    st.progress(0, text="Attempt the self-assessments to build your progress.")
st.caption("Instructor suggestion: ask students to explain the reason for each classification, not merely select an answer.")
