import streamlit as st
from pathlib import Path

# ---------------------------------------------------------
# Biostatistics Teaching Lab - Main Home Page
# Keep this file in the project root folder.
#
# Recommended structure:
# Biostatistics_Teaching_Lab/
#   Home.py
#   Lectures/
#       Lecture_01_Introduction_Biostatistics.py
#   Data/
#   Utils/
# ---------------------------------------------------------

st.set_page_config(
    page_title="Biostatistics Teaching Lab",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_DIR = Path(__file__).resolve().parent
LECTURE_1_FILE = PROJECT_DIR / "Lectures" / "Lecture_01_Introduction_Biostatistics.py"


def home_page():
    st.title("📊 Biostatistics Teaching Lab")
    st.subheader("B.Pharm | BP801T – Biostatistics and Research Methodology")

    st.write(
        "Welcome to the interactive Biostatistics Teaching Lab. "
        "The course is organised into 45 lecture-wise learning modules."
    )

    st.info(
        "Currently available: Lecture 1 – Introduction to Statistics and Biostatistics. "
        "The remaining lectures will be activated as their learning modules are developed."
    )

    st.markdown("### Course structure")

    units = [
        ("Unit I", "Lectures 1–10", "Introduction, descriptive statistics, correlation"),
        ("Unit II", "Lectures 11–20", "Regression, probability, distributions, sampling and parametric tests"),
        ("Unit III", "Lectures 21–30", "Non-parametric tests, research methodology, graphs and clinical studies"),
        ("Unit IV", "Lectures 31–38", "Blocking, confounding, regression modelling and statistical software"),
        ("Unit V", "Lectures 39–45", "Factorial designs and response surface methodology"),
    ]

    for unit, lecture_range, description in units:
        with st.container(border=True):
            left, right = st.columns([1, 4])
            with left:
                st.markdown(f"**{unit}**")
                st.caption(lecture_range)
            with right:
                st.write(description)

    st.markdown("### Available lecture")
    with st.container(border=True):
        st.markdown("#### Lecture 1 – Introduction to Statistics and Biostatistics")
        st.write(
            "Definitions of statistics and biostatistics; variables and their types; "
            "scales of measurement; data and sources of data; descriptive and inferential statistics."
        )
        st.caption("Includes explanations, pharmaceutical examples and interactive self-assessments.")

    st.markdown("### How to use the lab")
    st.write(
        "1. Select an available lecture from the navigation menu in the sidebar.\n"
        "2. Study the concepts in sequence.\n"
        "3. Attempt the self-assessment questions.\n"
        "4. Read the feedback and explanations before moving to the next question."
    )


home = st.Page(home_page, title="Home", icon="🏠", default=True)

if LECTURE_1_FILE.exists():
    lecture_1 = st.Page(
        str(LECTURE_1_FILE),
        title="Lecture 1 – Introduction",
        icon="📘",
    )
    pages = [home, lecture_1]
else:
    pages = [home]

navigation = st.navigation(pages)
navigation.run()

# A clear diagnostic is shown on the Home page if the lecture file is misplaced.
if not LECTURE_1_FILE.exists():
    st.sidebar.error(
        "Lecture 1 file was not found. Place "
        "'Lecture_01_Introduction_Biostatistics.py' inside the 'Lectures' folder."
    )
