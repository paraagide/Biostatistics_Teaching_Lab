import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Biostatistics Teaching Lab", page_icon="📊", layout="wide")

PROJECT_DIR = Path(__file__).resolve().parent
LECTURES_DIR = PROJECT_DIR / "Lectures"

LECTURE_PAGES = [
    ("Lecture 1 – Introduction", "Lecture_01_Introduction_Biostatistics.py", "📘"),
    ("Lecture 2 – Descriptive Statistics", "Lecture_02_Descriptive_Statistics.py", "📊"),
    ("Lecture 3 – Central Tendency", "Lecture_03_Central_Tendency.py", "📐"),
    ("Lecture 4 – Measures of Dispersion", "Lecture_04_Measures_of_Dispersion.py", "📏"),
    ("Lecture 5 – Correlation", "Lecture_05_Correlation.py", "↗️"),
    ("Lecture 6 – Formative Assessment", "Lecture_06_Formative_Assessment.py", "📝"),
    ("Lecture 7 – Introduction to Simple Linear Regression", "Lecture_07_Simple_Linear_Regression.py", "📈"),
    ("Lecture 8 – Least Squares Method", "Lecture_08_Least_Squares_Method.py", "📐"),
]

def home_page():
    st.title("📊 Biostatistics Teaching Lab")
    st.subheader("B.Pharm | BP801T – Biostatistics and Research Methodology")
    st.write("Welcome to the interactive, lecture-wise Biostatistics Teaching Lab.")
    st.info("Lecture 8 explores residuals and the least-squares method. Select it from the sidebar to compare a manually drawn line with the least-squares line, derive the regression equation and practise with pharmaceutical and health-science datasets.")

    st.markdown("### Course structure")
    units = [
        ("Unit I", "Lectures 1–6", "Introduction, descriptive statistics, central tendency, dispersion, correlation and formative assessment"),
        ("Unit II", "Lectures 7–9", "Simple linear regression: introduction, least squares method, interpretation and applications"),
        ("Unit III", "Lectures 10–20", "Probability, probability distributions, sampling and statistical inference"),
        ("Unit IV", "Lectures 21–35", "Parametric and non-parametric tests, research methodology and clinical studies"),
        ("Unit V", "Lectures 36–45", "Design of experiments, factorial designs and response surface methodology"),
    ]
    for unit, lecture_range, description in units:
        with st.container(border=True):
            left, right = st.columns([1, 4])
            left.markdown(f"**{unit}**")
            left.caption(lecture_range)
            right.write(description)

    st.markdown("### Available lectures")
    for title, filename, icon in LECTURE_PAGES:
        if (LECTURES_DIR / filename).exists():
            with st.container(border=True):
                st.markdown(f"#### {icon} {title}")
                st.caption("Open this lecture from the sidebar.")
        else:
            st.caption(f"{title} — page file not added yet.")

    st.markdown("### How to use the lab")
    st.write("1. Select a lecture from the sidebar.\n2. Study the explanations and pharmaceutical examples.\n3. Explore the interactive demonstrations.\n4. Attempt the activities and review the feedback.")

pages = [st.Page(home_page, title="Home", icon="🏠", default=True)]
for title, filename, icon in LECTURE_PAGES:
    file_path = LECTURES_DIR / filename
    if file_path.exists():
        pages.append(st.Page(str(file_path), title=title, icon=icon))

st.navigation(pages).run()
