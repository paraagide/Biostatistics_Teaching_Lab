import csv
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Lecture 6 | Formative Assessment",
    page_icon="📝",
    layout="wide",
)

st.title("📝 Lecture 6: Formative Assessment")
st.caption("BP801T – Biostatistics and Research Methodology | Lectures 1–5")

st.markdown(
    """
This assessment revises the concepts, worked examples and practical skills covered in
Lectures 1–5. Enter your roll number before starting. Your result is recorded against
that roll number when you submit the completed assessment.

**Instructions**
- There are 30 questions, each carrying 1 mark.
- Select one best answer for every question.
- You may review and change your answers before submission.
- Submit only when you are ready. Your score and feedback will then be displayed.
- Multiple attempts are allowed; each submitted attempt is recorded separately.
"""
)

# ---------------------------------------------------------------------
# Assessment question bank
# Each question has: topic, stem, four options, answer index, explanation.
# ---------------------------------------------------------------------
QUESTIONS = [
    {
        "topic": "Lecture 1 · Variables",
        "question": "A researcher records each patient's blood group as A, B, AB or O. How should this variable be classified?",
        "options": [
            "Categorical nominal",
            "Categorical ordinal",
            "Numerical interval",
            "Numerical ratio",
        ],
        "answer": 0,
        "explanation": "Blood groups are categories without a natural ranking. They are categorical and measured on the nominal scale.",
    },
    {
        "topic": "Lecture 1 · Measurement scales",
        "question": "Pain severity recorded as mild, moderate or severe is measured on which scale?",
        "options": ["Nominal", "Ordinal", "Interval", "Ratio"],
        "answer": 1,
        "explanation": "The categories have a meaningful order, but the distances between mild, moderate and severe are not known to be equal. This is ordinal data.",
    },
    {
        "topic": "Lecture 1 · Data sources",
        "question": "A student measures tablet disintegration time in the laboratory specifically for the current research project. This is an example of:",
        "options": [
            "Secondary data",
            "Published data",
            "Primary data",
            "Census data",
        ],
        "answer": 2,
        "explanation": "The measurements are collected first-hand for the current study, so they are primary data.",
    },
    {
        "topic": "Lecture 1 · Types of statistics",
        "question": "A researcher calculates the mean and standard deviation of the 50 patients enrolled in a study, without generalising beyond those 50 patients. This is primarily:",
        "options": [
            "Inferential statistics",
            "Descriptive statistics",
            "Predictive modelling",
            "Experimental design",
        ],
        "answer": 1,
        "explanation": "The mean and standard deviation summarise the observed sample. Summarising the data at hand is descriptive statistics.",
    },
    {
        "topic": "Lecture 2 · Frequency distributions",
        "question": "A dataset contains many distinct values of particle size measured in micrometres. Which frequency distribution is generally more suitable for presenting the data compactly?",
        "options": [
            "Ungrouped frequency distribution",
            "Grouped frequency distribution",
            "A list of patient identifiers",
            "A cumulative percentage alone",
        ],
        "answer": 1,
        "explanation": "Grouping observations into class intervals is useful when there are many distinct values or a wide range of continuous measurements.",
    },
    {
        "topic": "Lecture 2 · Graph selection",
        "question": "Which graph is generally most appropriate for displaying the frequency distribution of a continuous variable such as tablet weight?",
        "options": ["Pie chart", "Histogram", "Line graph of patient IDs", "Pictogram"],
        "answer": 1,
        "explanation": "A histogram displays continuous numerical data grouped into adjoining class intervals. Its bars touch because the intervals form a continuous scale.",
    },
    {
        "topic": "Lecture 2 · Relative frequency",
        "question": "In a sample of 40 tablets, 10 fall within a specified weight interval. What is the relative frequency of that interval?",
        "options": ["0.10", "0.20", "0.25", "0.40"],
        "answer": 2,
        "explanation": "Relative frequency = frequency / total observations = 10 / 40 = 0.25.",
    },
    {
        "topic": "Lecture 3 · Mean",
        "question": "For grouped data, which expression gives the direct-method arithmetic mean, where x is the class mark and f is its frequency?",
        "options": [
            "Σf / Σx",
            "Σfx / Σf",
            "Σx / Σf",
            "Σf(x − A)",
        ],
        "answer": 1,
        "explanation": "The grouped mean by the direct method is Σfx / Σf, where each class mark is weighted by its frequency.",
    },
    {
        "topic": "Lecture 3 · Step-deviation method",
        "question": "For grouped data with equal class widths, the step-deviation variable is defined as:",
        "options": [
            "u = x + A",
            "u = (x − A) / h",
            "u = (x + A)h",
            "u = h / (x − A)",
        ],
        "answer": 1,
        "explanation": "In the step-deviation method, u = (x − A) / h, where A is the assumed mean and h is the common class width.",
    },
    {
        "topic": "Lecture 3 · Median",
        "question": "The ordered observations are 4, 7, 9, 12, 15, 18. What is the median?",
        "options": ["9", "10", "10.5", "12"],
        "answer": 2,
        "explanation": "There are six observations, so the median is the average of the 3rd and 4th values: (9 + 12) / 2 = 10.5.",
    },
    {
        "topic": "Lecture 3 · Mode",
        "question": "A grouped continuous frequency distribution has its highest frequency in the interval 20–30. What is this interval called?",
        "options": [
            "Median class",
            "Modal class",
            "Class mark",
            "Cumulative class",
        ],
        "answer": 1,
        "explanation": "The interval with the highest frequency is the modal class. The mode formula for grouped continuous data estimates the mode within that class using adjacent class frequencies.",
    },
    {
        "topic": "Lecture 4 · Range",
        "question": "The measured tablet weights (mg) are 498, 501, 502, 504 and 505. What is their range?",
        "options": ["5 mg", "6 mg", "7 mg", "10 mg"],
        "answer": 2,
        "explanation": "Range = maximum − minimum = 505 − 498 = 7 mg.",
    },
    {
        "topic": "Lecture 4 · Dispersion",
        "question": "Which measure describes the spread of the middle 50% of observations and is relatively resistant to extreme values?",
        "options": [
            "Range",
            "Interquartile range",
            "Coefficient of variation",
            "Arithmetic mean",
        ],
        "answer": 1,
        "explanation": "The interquartile range is Q3 − Q1 and describes the spread of the middle 50% of observations. It is less affected by extreme values than the range.",
    },
    {
        "topic": "Lecture 4 · Sample variance",
        "question": "A sample variance is calculated after estimating the sample mean from the same observations. Which denominator is used in the usual unbiased sample-variance formula?",
        "options": ["n", "n + 1", "n − 1", "n − 2"],
        "answer": 2,
        "explanation": "The usual sample variance divides the sum of squared deviations from the sample mean by n − 1. Estimating the mean imposes one constraint on the deviations, leaving n − 1 degrees of freedom.",
    },
    {
        "topic": "Lecture 4 · Coefficient of variation",
        "question": "A researcher wants to compare relative variability between two measurements expressed in different units. Which measure is designed for this purpose when the means are meaningful and non-zero?",
        "options": [
            "Range",
            "Sample variance",
            "Coefficient of variation",
            "Interquartile range",
        ],
        "answer": 2,
        "explanation": "The coefficient of variation is SD / mean × 100%. It expresses variability relative to the mean and is useful for comparing scales when the mean is meaningful and non-zero.",
    },
    {
        "topic": "Lecture 5 · Correlation",
        "question": "As the value of X increases, Y generally decreases in a roughly straight-line pattern. Which description best fits this relationship?",
        "options": [
            "Positive correlation",
            "Negative correlation",
            "Perfect zero correlation",
            "A causal relationship is established",
        ],
        "answer": 1,
        "explanation": "When higher X values tend to accompany lower Y values, the association is negative. Correlation alone does not establish causation.",
    },
    {
        "topic": "Lecture 5 · Covariance",
        "question": "Why is the numerical magnitude of covariance difficult to compare between different pairs of variables?",
        "options": [
            "Covariance is always between −1 and +1",
            "Covariance depends on the units and scales of the variables",
            "Covariance cannot be negative",
            "Covariance ignores paired observations",
        ],
        "answer": 1,
        "explanation": "Covariance is expressed in the product of the two variables' units. Changing a variable's scale changes the numerical magnitude, which is why standardised correlation is easier to compare.",
    },
    {
        "topic": "Lecture 5 · Pearson correlation",
        "question": "For paired observations standardised using sample means and sample standard deviations, which expression gives Pearson's sample correlation coefficient?",
        "options": [
            "r = Σ(zx + zy) / n",
            "r = Σ(zx zy) / (n − 1)",
            "r = Σ(zx² + zy²) / (n − 1)",
            "r = Σzx / Σzy",
        ],
        "answer": 1,
        "explanation": "Using sample Z-scores, Pearson's sample correlation is the sum of paired Z-score products divided by n − 1.",
    },
    {
        "topic": "Lecture 5 · Vector geometry",
        "question": "The centred X and Y data vectors form an angle of 120°. What is Pearson's correlation coefficient, to three decimal places?",
        "options": ["+0.500", "−0.500", "−0.866", "+0.866"],
        "answer": 1,
        "explanation": "Pearson's r equals cos θ. cos 120° = −0.5, so r = −0.500. An obtuse angle corresponds to a negative dot product and negative correlation.",
    },
    {
        "topic": "Lecture 5 · Correlation limits",
        "question": "Why must Pearson's correlation coefficient lie between −1 and +1?",
        "options": [
            "Because covariance is always positive",
            "Because the cosine of an angle cannot be outside −1 to +1",
            "Because all observations are standardised to values between −1 and +1",
            "Because the sample size is always greater than two",
        ],
        "answer": 1,
        "explanation": "Pearson's r is the cosine of the angle between the centred data vectors. The cosine function is bounded by −1 and +1, so r has the same limits.",
    },

    {
        "topic": "Calculation 1 · Mean",
        "question": "The assay results (%) for five tablets are 96, 98, 100, 102 and 104. What is the arithmetic mean?",
        "options": ["98%", "99%", "100%", "102%"],
        "answer": 2,
        "explanation": "Mean = Σx/n = (96 + 98 + 100 + 102 + 104)/5 = 500/5 = 100%.",
    },
    {
        "topic": "Calculation 2 · Median",
        "question": "The disintegration times (minutes) are 12, 8, 15, 10, 9 and 14. What is the median?",
        "options": ["10 minutes", "11 minutes", "11.5 minutes", "12 minutes"],
        "answer": 1,
        "explanation": "Arrange the values: 8, 9, 10, 12, 14, 15. Since n = 6, the median is the average of the 3rd and 4th values: (10 + 12)/2 = 11 minutes.",
    },
    {
        "topic": "Calculation 3 · Mode",
        "question": "The number of tablets rejected in six batches was 2, 3, 2, 4, 5 and 2. What is the mode?",
        "options": ["2", "3", "4", "5"],
        "answer": 0,
        "explanation": "The value 2 occurs three times, more frequently than any other value. Therefore, the mode is 2 rejected tablets.",
    },
    {
        "topic": "Calculation 4 · Sample standard deviation",
        "question": "For the observations 2, 4, 6 and 8, what is the sample standard deviation? Use the n − 1 denominator.",
        "options": ["2.000", "2.236", "2.582", "3.162"],
        "answer": 2,
        "explanation": "Mean = 5. Squared deviations are 9, 1, 1 and 9; their sum is 20. Sample variance = 20/(4 − 1) = 6.667. Sample SD = √6.667 ≈ 2.582.",
    },
    {
        "topic": "Calculation 5 · Range",
        "question": "The particle sizes (µm) are 12, 15, 19, 21 and 28. What is the range?",
        "options": ["12 µm", "15 µm", "16 µm", "17 µm"],
        "answer": 2,
        "explanation": "Range = maximum − minimum = 28 − 12 = 16 µm.",
    },
    {
        "topic": "Calculation 6 · Pearson correlation",
        "question": "For X = 1, 2, 3 and Y = 2, 4, 6, what is Pearson's correlation coefficient?",
        "options": ["−1", "−0.5", "0", "+1"],
        "answer": 3,
        "explanation": "Every Y value is exactly twice its corresponding X value. The points lie exactly on a straight line with positive slope, so the Pearson correlation is +1.",
    },
    {
        "topic": "Calculation 7 · Mean",
        "question": "The daily number of prescriptions dispensed over five days was 5, 7, 7, 9 and 12. What was the mean number per day?",
        "options": ["7", "8", "8.5", "9"],
        "answer": 1,
        "explanation": "Mean = (5 + 7 + 7 + 9 + 12)/5 = 40/5 = 8 prescriptions per day.",
    },
    {
        "topic": "Calculation 8 · Median",
        "question": "The patient follow-up durations (months) are 4, 6, 6, 8, 10 and 12. What is the median?",
        "options": ["6 months", "7 months", "8 months", "7.5 months"],
        "answer": 1,
        "explanation": "The values are already ordered. With six observations, median = average of the 3rd and 4th values = (6 + 8)/2 = 7 months.",
    },
    {
        "topic": "Calculation 9 · Sample standard deviation",
        "question": "For the observations 1, 3, 5, 7 and 9, what is the sample standard deviation? Use the n − 1 denominator.",
        "options": ["2.000", "2.828", "3.162", "4.000"],
        "answer": 2,
        "explanation": "Mean = 5. The squared deviations sum to 16 + 4 + 0 + 4 + 16 = 40. Sample variance = 40/(5 − 1) = 10. Sample SD = √10 ≈ 3.162.",
    },
    {
        "topic": "Calculation 10 · Pearson correlation",
        "question": "For the paired observations X = 1, 2, 3, 4 and Y = 2, 3, 5, 4, what is Pearson's correlation coefficient?",
        "options": ["+0.30", "+0.50", "+0.70", "+1.00"],
        "answer": 2,
        "explanation": "The means are x̄ = 2.5 and ȳ = 3.5. The sum of cross-products of deviations is 3.5; the sums of squared deviations are 5 for X and 5 for Y. Thus r = 3.5/√(5 × 5) = 3.5/5 = +0.70.",
    },
]

RESULT_COLUMNS = [
    "attempt_id",
    "submitted_at_utc",
    "roll_number",
    "score",
    "maximum_score",
    "percentage",
    "correct_count",
    "incorrect_count",
    "answers_json",
]

def get_result_storage():
    """Return ('google_sheets' or 'local_csv', detail)."""
    try:
        if (
            "gcp_service_account" in st.secrets
            and "quiz_storage" in st.secrets
            and st.secrets["quiz_storage"].get("spreadsheet_id")
        ):
            return "google_sheets", None
    except Exception:
        pass
    return "local_csv", None


def save_to_google_sheets(row):
    """Append a result row to the configured Google Sheet."""
    import gspread

    service_account = dict(st.secrets["gcp_service_account"])
    client = gspread.service_account_from_dict(service_account)
    spreadsheet_id = st.secrets["quiz_storage"]["spreadsheet_id"]
    worksheet_name = st.secrets["quiz_storage"].get("worksheet", "Lecture6Results")
    spreadsheet = client.open_by_key(spreadsheet_id)

    try:
        worksheet = spreadsheet.worksheet(worksheet_name)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(
            title=worksheet_name,
            rows=1000,
            cols=len(RESULT_COLUMNS),
        )

    if worksheet.row_count == 0 or not worksheet.get("A1"):
        worksheet.append_row(RESULT_COLUMNS, value_input_option="USER_ENTERED")

    worksheet.append_row(
        [row.get(column, "") for column in RESULT_COLUMNS],
        value_input_option="USER_ENTERED",
    )


def save_to_local_csv(row):
    """Fallback for local testing; Streamlit Community Cloud disk is not durable."""
    data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "lecture6_results.csv"
    file_exists = results_path.exists()

    with results_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_COLUMNS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({column: row.get(column, "") for column in RESULT_COLUMNS})

    return results_path


def persist_result(row):
    provider, _ = get_result_storage()
    if provider == "google_sheets":
        save_to_google_sheets(row)
        return "google_sheets"
    return "local_csv"


# ---------------------------------------------------------------------
# Student identification and attempt state
# ---------------------------------------------------------------------
if "lecture6_submitted" not in st.session_state:
    st.session_state.lecture6_submitted = False
if "lecture6_result" not in st.session_state:
    st.session_state.lecture6_result = None

st.subheader("1. Student identification")
roll_number = st.text_input(
    "Enter your roll number",
    placeholder="e.g. 23PH001",
    max_chars=40,
    key="lecture6_roll_number",
).strip()

st.caption("Use the roll number assigned by your college. Do not enter passwords or other sensitive information.")

st.divider()
st.subheader("2. Formative assessment")
st.write(f"**Total questions:** {len(QUESTIONS)}  |  **Maximum score:** {len(QUESTIONS)} marks")

if st.session_state.lecture6_submitted:
    result = st.session_state.lecture6_result
    st.success("This attempt has been submitted and recorded.")
    st.metric("Your score", f"{result['score']} / {result['maximum_score']}")
    st.metric("Percentage", f"{result['percentage']:.1f}%")
    st.write(f"Roll number: **{result['roll_number']}**")
    st.write(f"Correct answers: **{result['correct_count']}**")
    st.write(f"Incorrect answers: **{result['incorrect_count']}**")

    with st.expander("Review your answers and feedback", expanded=True):
        for i, item in enumerate(QUESTIONS):
            chosen = result["answers"].get(str(i), None)
            correct = item["answer"]
            st.markdown(f"**Q{i+1}. {item['question']}**")
            if chosen is None:
                st.write("Your answer: Not answered")
            else:
                st.write(f"Your answer: {item['options'][chosen]}")
            st.write(f"Correct answer: **{item['options'][correct]}**")
            st.caption(item["explanation"])
            st.divider()

    if st.button("Start a new attempt", type="primary", key="lecture6_new_attempt"):
        st.session_state.lecture6_submitted = False
        st.session_state.lecture6_result = None
        for i in range(len(QUESTIONS)):
            st.session_state.pop(f"lecture6_q{i}", None)
        st.rerun()

else:
    with st.form("lecture6_assessment_form"):
        answers = {}
        for i, item in enumerate(QUESTIONS):
            st.markdown(f"**Question {i+1} of {len(QUESTIONS)} · {item['topic']}**")
            st.write(item["question"])
            answers[str(i)] = st.radio(
                "Select one answer",
                options=list(range(len(item["options"]))),
                format_func=lambda choice, opts=item["options"]: opts[choice],
                key=f"lecture6_q{i}",
                index=None,
                horizontal=False,
            )
            st.divider()

        submitted = st.form_submit_button(
            "Submit formative assessment",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not roll_number:
            st.error("Please enter your roll number before submitting.")
        elif any(value is None for value in answers.values()):
            st.error("Please answer all 30 questions before submitting.")
        else:
            correct_count = sum(
                1 for i, item in enumerate(QUESTIONS)
                if answers[str(i)] == item["answer"]
            )
            maximum = len(QUESTIONS)
            incorrect_count = maximum - correct_count
            now = datetime.now(timezone.utc).isoformat(timespec="seconds")
            result = {
                "attempt_id": str(uuid.uuid4()),
                "submitted_at_utc": now,
                "roll_number": roll_number,
                "score": correct_count,
                "maximum_score": maximum,
                "percentage": round(correct_count / maximum * 100, 2),
                "correct_count": correct_count,
                "incorrect_count": incorrect_count,
                "answers": answers,
            }
            answer_record = {
                f"Q{i+1}": {
                    "topic": item["topic"],
                    "selected_answer": item["options"][answers[str(i)]],
                    "correct_answer": item["options"][item["answer"]],
                    "is_correct": answers[str(i)] == item["answer"],
                }
                for i, item in enumerate(QUESTIONS)
            }
            row = {
                **{key: result[key] for key in RESULT_COLUMNS if key in result},
                "answers_json": json.dumps(answer_record, ensure_ascii=False),
            }

            try:
                provider = persist_result(row)
                result["storage_provider"] = provider
                st.session_state.lecture6_result = result
                st.session_state.lecture6_submitted = True
                st.rerun()
            except Exception as exc:
                st.error(
                    "Your answers were graded, but the result could not be saved. "
                    "Please inform your instructor and do not repeatedly submit. "
                    f"Storage error: {exc}"
                )

# ---------------------------------------------------------------------
# Instructor setup and local export
# ---------------------------------------------------------------------
st.divider()
with st.expander("Instructor information: score collection and storage"):
    st.markdown(
        """
**Recommended for the deployed Streamlit Community Cloud app: Google Sheets storage**

A Streamlit Community Cloud app should not use a local CSV file as its permanent
class register: its local filesystem is not guaranteed to persist across restarts
or redeployments. For reliable collection from multiple students, connect the app
to a Google Sheet.

1. Create a Google Sheet, for example **BP801T Lecture 6 Results**.
2. Create a Google Cloud service account and enable the Google Sheets API and Google Drive API.
3. Download its JSON key. Share the Google Sheet with the service account's email address and give it Editor access.
4. In Streamlit Community Cloud, open the app's **Settings → Secrets** and add the service-account JSON and spreadsheet ID in the structure shown below.
5. Add `gspread` to `requirements.txt` and redeploy.

Example `secrets.toml` structure (replace all example values with your own credentials):

```toml
[quiz_storage]
spreadsheet_id = "YOUR_GOOGLE_SHEET_ID"
worksheet = "Lecture6Results"

[gcp_service_account]
type = "service_account"
project_id = "YOUR_PROJECT_ID"
private_key_id = "YOUR_PRIVATE_KEY_ID"
private_key = "-----BEGIN PRIVATE KEY-----\\nYOUR_PRIVATE_KEY\\n-----END PRIVATE KEY-----\\n"
client_email = "YOUR_SERVICE_ACCOUNT_EMAIL"
client_id = "YOUR_CLIENT_ID"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "YOUR_CLIENT_CERTIFICATE_URL"
```

The app automatically creates the `Lecture6Results` worksheet if it does not exist.
Each submission creates a separate row with roll number, UTC submission time,
score, percentage, and the selected answers. Multiple attempts are retained.

**Local testing:** If Google Sheets secrets are not configured, results are appended
to `data/lecture6_results.csv`. This fallback is useful when running Streamlit locally,
but it is not a reliable permanent store on Streamlit Community Cloud.
"""
    )

st.caption(
    "Assessment scope: Lecture 1 (statistics, variables, measurement scales, data sources); "
    "Lecture 2 (frequency distributions, relative frequency and graphs); "
    "Lecture 3 (mean, median, mode and grouped-data methods); "
    "Lecture 4 (range, IQR, variance, SD, degrees of freedom and CV); "
    "Lecture 5 (correlation, covariance, Z-scores, dot product, projection and vector angle)."
)
