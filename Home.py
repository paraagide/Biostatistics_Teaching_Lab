
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Biostatistics Teaching Lab",
    page_icon="📊",
    layout="wide"
)

PROJECT_DIR = Path(__file__).resolve().parent
LECTURES_DIR = PROJECT_DIR / "Lectures"

LECTURE_PAGES = [
    ("Lecture 1 – Introduction",
     "Lecture_01_Introduction_Biostatistics.py", "📘"),

    ("Lecture 2 – Descriptive Statistics",
     "Lecture_02_Descriptive_Statistics.py", "📊"),

    ("Lecture 3 – Measures of Central Tendency",
     "Lecture_03_Central_Tendency.py", "📈"),
    
    ("Lecture 4 – Measures of Dispersion",
 "Lecture_04_Measures_of_Dispersion.py", "📉"),
]


def home_page():

    st.title("📊 Biostatistics Teaching Lab")
    st.subheader(
        "B.Pharm | BP801T – Biostatistics and Research Methodology"
    )

    st.write(
        "Welcome to the interactive, lecture-wise Biostatistics Teaching Lab."
    )

    available_count = sum(
        1 for _, filename, _ in LECTURE_PAGES
        if (LECTURES_DIR / filename).is_file()
    )

    st.info(
        f"{available_count} lectures are currently available. "
        "Further lectures will be activated as they are developed."
    )

    st.markdown("### Course structure")

    units = [
        ("Unit I", "Lectures 1–10",
         "Introduction, frequency distribution, central tendency, dispersion and correlation"),

        ("Unit II", "Lectures 11–20",
         "Regression, probability, distributions, sampling and parametric tests"),

        ("Unit III", "Lectures 21–30",
         "Non-parametric tests, research methodology, graphs and clinical studies"),

        ("Unit IV", "Lectures 31–38",
         "Blocking, confounding, regression modelling and statistical software"),

        ("Unit V", "Lectures 39–45",
         "Factorial designs and response surface methodology"),
    ]

    for unit, lecture_range, description in units:

        with st.container(border=True):

            left, right = st.columns([1, 4])

            left.markdown(f"**{unit}**")
            left.caption(lecture_range)

            right.write(description)

    st.markdown("### Available lectures")

    for title, filename, icon in LECTURE_PAGES:

        if (LECTURES_DIR / filename).is_file():

            with st.container(border=True):

                st.markdown(f"#### {icon} {title}")
                st.caption("Open this lecture from the sidebar.")

        else:

            st.warning(
                f"{title}: missing file. "
                f"Expected: Lectures/{filename}"
            )

    st.markdown("### How to use the lab")

    st.write(
        "1. Select a lecture from the sidebar.\n"
        "2. Study the explanations and pharmaceutical examples.\n"
        "3. Explore the interactive demonstrations.\n"
        "4. Attempt the activities and review the feedback."
    )


pages = [
    st.Page(home_page, title="Home", icon="🏠", default=True)
]

for title, filename, icon in LECTURE_PAGES:

    file_path = LECTURES_DIR / filename

    if file_path.is_file():

        pages.append(
            st.Page(str(file_path), title=title, icon=icon)
        )

st.navigation(pages).run()
