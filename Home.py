
from pathlib import Path
import streamlit as st

# --------------------------------------------------
# Page configuration
# --------------------------------------------------
st.set_page_config(
    page_title="Biostatistics Teaching Lab",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# Project paths
# --------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent
LECTURES_DIR = PROJECT_DIR / "Lectures"

# --------------------------------------------------
# Lecture registry
# --------------------------------------------------
LECTURE_PAGES = [
    (
        "Lecture 1 – Introduction to Biostatistics",
        "Lecture_01_Introduction_Biostatistics.py",
        "📘"
    ),
    (
        "Lecture 2 – Descriptive Statistics",
        "Lecture_02_Descriptive_Statistics.py",
        "📊"
    ),
    (
        "Lecture 3 – Measures of Central Tendency",
        "Lecture_03_Central_Tendency.py",
        "📈"
    ),
    (
        "Lecture 4 – Measures of Dispersion",
        "Lecture_04_Measures_of_Dispersion.py",
        "📉"
    ),
    (
        "Lecture 5 – Correlation",
        "Lecture_05_Correlation.py",
        "🔗"
    ),
]

# --------------------------------------------------
# Home page
# --------------------------------------------------
def home_page():

    st.title("📊 Biostatistics Teaching Lab")

    st.subheader(
        "BP801T – Biostatistics and Research Methodology"
    )

    st.write(
        """
        Welcome to the interactive Biostatistics Teaching Lab.

        This platform is designed to help students understand
        statistical concepts through explanations, worked examples,
        interactive demonstrations and practical exercises.
        """
    )

    st.divider()

    st.header("📚 Course Structure")

    st.write(
        "Select a lecture from the navigation menu to begin learning."
    )

    available_count = 0

    for title, filename, icon in LECTURE_PAGES:

        lecture_path = LECTURES_DIR / filename

        if lecture_path.exists():
            available_count += 1
            st.success(f"{icon} {title}")
        else:
            st.warning(
                f"{icon} {title} – Lecture file not yet available"
            )

    st.divider()

    st.header("🎯 Learning approach")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📖 Learn")
        st.write(
            "Understand statistical concepts through "
            "structured explanations and formulae."
        )

    with col2:
        st.markdown("### 📊 Explore")
        st.write(
            "Work with datasets, tables, graphs and "
            "interactive statistical demonstrations."
        )

    with col3:
        st.markdown("### ✍️ Practise")
        st.write(
            "Calculate statistical measures and enter "
            "your answers to receive immediate feedback."
        )

    st.divider()

    st.header("📁 Working with datasets")

    st.write(
        """
        Depending on the lecture, students can work with:

        1. The teaching dataset available in the repository's data folder.
        2. Their own uploaded Excel or CSV files.
        3. Values entered directly into interactive tables.
        """
    )

    st.divider()

    st.caption(
        "Biostatistics Teaching Lab | "
        "Pharmacy Education | Interactive Learning"
    )


# --------------------------------------------------
# Streamlit multipage navigation
# --------------------------------------------------

pages = [
    st.Page(
        home_page,
        title="Home",
        icon="🏠",
        default=True
    )
]

# Add lecture pages only when their files exist
for title, filename, icon in LECTURE_PAGES:

    lecture_path = LECTURES_DIR / filename

    if lecture_path.exists():

        pages.append(
            st.Page(
                str(lecture_path),
                title=title,
                icon=icon
            )
        )

# Run navigation
st.navigation(pages).run()

