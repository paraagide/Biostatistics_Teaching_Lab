import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Biostatistics Teaching Lab",
    page_icon="📊",
    layout="wide",
)

PROJECT_DIR = Path(__file__).resolve().parent
LECTURES_DIR = PROJECT_DIR / "Lectures"

LECTURE_PAGES = [
    ("Lecture 1 – Introduction to Biostatistics", "Lecture_01_Introduction_Biostatistics.py", "📘"),
    ("Lecture 2 – Descriptive Statistics", "Lecture_02_Descriptive_Statistics.py", "📊"),
    ("Lecture 3 – Central Tendency", "Lecture_03_Central_Tendency.py", "📈"),
    ("Lecture 4 – Measures of Dispersion", "Lecture_04_Measures_of_Dispersion.py", "📉"),
    ("Lecture 5 – Correlation", "Lecture_05_Correlation.py", "🔗"),
    ("Lecture 6 – Formative Assessment", "Lecture_06_Formative_Assessment.py", "📝"),
]


def home_page():
    st.title("📊 Biostatistics Teaching Lab")
    st.subheader("B.Pharm | BP801T – Biostatistics and Research Methodology")
    st.write(
        "Welcome to the interactive, lecture-wise Biostatistics Teaching Lab. "
        "Study each lecture, explore the demonstrations and use Lecture 6 to assess "
        "your understanding of the first five lectures."
    )

    st.markdown("### Available lectures")
    available = 0
    for title, filename, icon in LECTURE_PAGES:
        if (LECTURES_DIR / filename).exists():
            available += 1
            with st.container(border=True):
                st.markdown(f"**{icon} {title}**")
                st.caption("Open this module from the navigation menu.")
        else:
            st.warning(f"{title}: file not found. Expected: Lectures/{filename}")

    st.info(f"{available} of {len(LECTURE_PAGES)} lecture files are available.")

    st.markdown("### Lecture 6 – Formative Assessment")
    st.write(
        "The assessment covers the concepts, calculations and practical skills from "
        "Lectures 1–5. Students enter their roll number, answer the questions and "
        "submit. Each attempt is recorded with its score and answer selections."
    )
    st.markdown("### Course structure")
    units = [
        ("Unit I", "Lectures 1–10", "Introduction, descriptive statistics, correlation and regression"),
        ("Unit II", "Lectures 11–20", "Probability, distributions, sampling and parametric tests"),
        ("Unit III", "Lectures 21–30", "Non-parametric tests, research methodology and clinical studies"),
        ("Unit IV", "Lectures 31–38", "Design principles, modelling and statistical software"),
        ("Unit V", "Lectures 39–45", "Factorial designs and response surface methodology"),
    ]
    for unit, lecture_range, description in units:
        with st.container(border=True):
            left, right = st.columns([1, 4])
            left.markdown(f"**{unit}**")
            left.caption(lecture_range)
            right.write(description)

    st.caption("Biostatistics Teaching Lab | BP801T | Pharmacy Education")


pages = [st.Page(home_page, title="Home", icon="🏠", default=True)]
for title, filename, icon in LECTURE_PAGES:
    file_path = LECTURES_DIR / filename
    if file_path.exists():
        pages.append(st.Page(str(file_path), title=title, icon=icon))

st.navigation(pages).run()
