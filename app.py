from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path
from typing import Any

import streamlit as st


# -----------------------------------------------------------------------------
# App configuration and storage
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Campus | School Management",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
DATABASE = APP_DIR / "School_Management_Data.json"
DEFAULT_DATA: dict[str, list[dict[str, Any]]] = {"Students": [], "Teachers": []}


def load_data() -> dict[str, list[dict[str, Any]]]:
    """Load the JSON database, creating an empty one when it doesn't exist."""
    if not DATABASE.exists():
        return {"Students": [], "Teachers": []}

    try:
        with DATABASE.open("r", encoding="utf-8") as data_file:
            raw = data_file.read().strip()
            if not raw:
                return {"Students": [], "Teachers": []}
            data = json.loads(raw)
    except json.JSONDecodeError as exc:
        st.error(
            "The database file contains invalid JSON. Please correct or restore "
            f"**{DATABASE.name}** before continuing. Details: {exc}"
        )
        st.stop()
    except OSError as exc:
        st.error(f"Could not open the database file: {exc}")
        st.stop()

    if not isinstance(data, dict):
        st.error("The database format is invalid. The top level must be a JSON object.")
        st.stop()

    students = data.get("Students", [])
    teachers = data.get("Teachers", [])
    if not isinstance(students, list) or not isinstance(teachers, list):
        st.error("The database must contain 'Students' and 'Teachers' lists.")
        st.stop()

    return {"Students": students, "Teachers": teachers}


def save_data() -> None:
    """Save atomically to reduce the chance of a partially written database."""
    temporary_file = DATABASE.with_suffix(".tmp")
    try:
        with temporary_file.open("w", encoding="utf-8") as data_file:
            json.dump(DATA, data_file, indent=4, ensure_ascii=False)
        temporary_file.replace(DATABASE)
    except OSError as exc:
        st.error(f"Could not save the database: {exc}")
        raise


DATA = load_data()


# -----------------------------------------------------------------------------
# Validation and formatting helpers
# -----------------------------------------------------------------------------
def valid_email(email: str) -> bool:
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email.strip()))


def student_average(student: dict[str, Any]) -> float:
    grades = student.get("grade", {})
    if not isinstance(grades, dict) or not grades:
        return 0.0
    values = [float(value) for value in grades.values()]
    return sum(values) / len(values)


def find_student_by_roll(roll: str) -> dict[str, Any] | None:
    target = roll.strip().casefold()
    return next(
        (item for item in DATA["Students"] if str(item.get("Rollno", "")).strip().casefold() == target),
        None,
    )


def find_teacher_by_id(employee_id: str) -> dict[str, Any] | None:
    target = employee_id.strip().casefold()
    return next(
        (item for item in DATA["Teachers"] if str(item.get("empID", "")).strip().casefold() == target),
        None,
    )


def show_page_heading(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f'<div class="page-heading"><div class="eyebrow">{eyebrow}</div>'
        f'<h1>{title}</h1><p>{description}</p></div>',
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str | int, note: str, icon: str) -> None:
    st.markdown(
        f'<div class="metric-card"><div class="metric-top"><span>{label}</span>'
        f'<span class="metric-icon">{icon}</span></div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def student_table_rows(students: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for student in students:
        rows.append(
            {
                "Name": student.get("name", "—"),
                "Roll number": student.get("Rollno", "—"),
                "Age": student.get("age", "—"),
                "Email": student.get("email", "—"),
                "Subjects graded": len(student.get("grade", {})),
                "Average": f"{student_average(student):.1f}%" if student.get("grade") else "—",
            }
        )
    return rows


def teacher_table_rows(teachers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "Name": teacher.get("name", "—"),
            "Employee ID": teacher.get("empID", "—"),
            "Age": teacher.get("age", "—"),
            "Email": teacher.get("email", "—"),
            "Subject": teacher.get("subject", "—"),
        }
        for teacher in teachers
    ]


# -----------------------------------------------------------------------------
# Visual system — high contrast, restrained navy / ivory / teal
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
      :root {
        --ink: #182536;
        --muted: #596779;
        --paper: #F4F6F8;
        --white: #FFFFFF;
        --navy: #17283D;
        --navy-soft: #243A53;
        --teal: #176B67;
        --teal-dark: #105653;
        --line: #DCE3E9;
        --gold: #C49A52;
      }

      html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
      [data-testid="stAppViewContainer"] { background: var(--paper); color: var(--ink); }
      [data-testid="stHeader"] { background: rgba(244,246,248,0.92); }
      [data-testid="stMain"] { background: var(--paper); }
      .block-container { max-width: 1440px; padding-top: 2.1rem; padding-bottom: 3rem; }

      /* Sidebar */
      [data-testid="stSidebar"] { background: var(--navy); border-right: 1px solid #263B53; }
      [data-testid="stSidebar"] > div:first-child { background: var(--navy); }
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
      [data-testid="stSidebar"] label,
      [data-testid="stSidebar"] span { color: #F4F7FA !important; }
      [data-testid="stSidebar"] .stRadio label p { color: #E8EEF4 !important; font-weight: 500; }
      [data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: 0.32rem; }
      [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 0.58rem 0.7rem; border-radius: 9px; transition: background 0.15s ease;
      }
      [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: #243A53; }
      .brand-lockup { padding: 0.45rem 0.15rem 1.5rem; border-bottom: 1px solid #34485D; margin-bottom: 1.35rem; }
      .brand-mark { width: 39px; height: 39px; border-radius: 11px; display: inline-flex; align-items: center; justify-content: center; background: #E8F2EF; color: #145B56; font-weight: 800; font-size: 1rem; margin-bottom: 0.75rem; }
      .brand-name { color: #FFFFFF; font-size: 1.18rem; font-weight: 750; letter-spacing: 0.02em; }
      .brand-sub { color: #C3CFDA; font-size: 0.72rem; letter-spacing: 0.14em; text-transform: uppercase; margin-top: 0.22rem; }
      .sidebar-foot { color: #C3CFDA; font-size: 0.76rem; line-height: 1.55; border-top: 1px solid #34485D; padding-top: 1rem; margin-top: 2rem; }

      /* Headings and page layout */
      .page-heading { margin: 0.2rem 0 1.55rem; }
      .eyebrow { color: var(--teal); font-size: 0.73rem; font-weight: 750; letter-spacing: 0.16em; text-transform: uppercase; margin-bottom: 0.48rem; }
      .page-heading h1 { color: var(--ink); font-size: clamp(1.9rem, 3vw, 2.55rem); line-height: 1.12; letter-spacing: -0.045em; margin: 0; font-weight: 760; }
      .page-heading p { color: var(--muted); margin: 0.55rem 0 0; font-size: 0.98rem; max-width: 760px; }
      .section-title { color: var(--ink); font-size: 1.15rem; font-weight: 720; letter-spacing: -0.02em; margin: 0.35rem 0 0.25rem; }
      .section-caption { color: var(--muted); font-size: 0.87rem; margin: 0 0 1rem; }
      .section-rule { height: 1px; background: var(--line); margin: 1.45rem 0; }

      /* Dashboard metrics */
      .metric-card { background: var(--white); border: 1px solid var(--line); border-radius: 13px; padding: 1.05rem 1.15rem 1rem; min-height: 135px; box-shadow: 0 3px 14px rgba(24,37,54,0.035); }
      .metric-top { display: flex; justify-content: space-between; align-items: center; color: #536174; font-size: 0.82rem; font-weight: 650; }
      .metric-icon { display: inline-flex; align-items: center; justify-content: center; width: 31px; height: 31px; border-radius: 9px; background: #EAF3F2; color: var(--teal-dark); font-size: 0.95rem; }
      .metric-value { color: var(--ink); font-size: 2rem; line-height: 1.2; font-weight: 760; letter-spacing: -0.04em; margin-top: 0.55rem; }
      .metric-note { color: #647184; font-size: 0.76rem; margin-top: 0.2rem; }

      /* Content surfaces */
      div[data-testid="stForm"], .surface { background: var(--white); border: 1px solid var(--line); border-radius: 13px; padding: 1.1rem 1.2rem; }
      div[data-testid="stForm"] { box-shadow: 0 3px 14px rgba(24,37,54,0.025); }
      [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }
      [data-testid="stAlert"] { border-radius: 10px; }

      /* Inputs: dark text on white controls for predictable contrast */
      label, .stTextInput label, .stNumberInput label, .stSelectbox label, .stTextArea label, .stRadio label, .stDateInput label {
        color: #263548 !important; font-weight: 650 !important;
      }
      [data-baseweb="input"] > div, [data-baseweb="textarea"] > div,
      [data-baseweb="select"] > div, [data-baseweb="base-input"] {
        background: #FFFFFF !important; border-color: #C8D2DC !important; color: #182536 !important;
      }
      input, textarea { color: #182536 !important; -webkit-text-fill-color: #182536 !important; }
      input::placeholder, textarea::placeholder { color: #758294 !important; -webkit-text-fill-color: #758294 !important; opacity: 1 !important; }
      [data-baseweb="select"] *, [data-baseweb="popover"] *, [role="listbox"] * { color: #182536 !important; }
      [data-baseweb="select"] svg { color: #536174 !important; }
      [data-testid="stNumberInput"] button { color: #263548 !important; background: #F3F6F8 !important; }
      [data-testid="stCaptionContainer"] p, .stCaption { color: #647184 !important; }

      /* Buttons */
      .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: var(--teal) !important; color: #FFFFFF !important; border: 1px solid var(--teal) !important;
        border-radius: 8px !important; font-weight: 680 !important; min-height: 2.55rem;
      }
      .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        background: var(--teal-dark) !important; border-color: var(--teal-dark) !important; color: #FFFFFF !important;
      }
      .stButton > button:focus, [data-testid="stFormSubmitButton"] > button:focus { box-shadow: 0 0 0 0.2rem rgba(23,107,103,0.2) !important; }
      [data-testid="stTabs"] button { color: #465568 !important; font-weight: 650; }
      [data-testid="stTabs"] button[aria-selected="true"] { color: var(--teal-dark) !important; }
      [data-testid="stMarkdownContainer"] p { color: inherit; }
      .profile-name { color: var(--ink); font-size: 1.35rem; font-weight: 750; letter-spacing: -0.025em; }
      .profile-meta { color: var(--muted); font-size: 0.88rem; margin-top: 0.2rem; }
      .empty-state { background: #FFFFFF; border: 1px dashed #BCC8D3; border-radius: 12px; padding: 1.4rem; color: #536174; }
      @media (max-width: 700px) { .block-container { padding-left: 1rem; padding-right: 1rem; } .metric-card { min-height: 120px; } }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Sidebar navigation
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand-lockup"><div class="brand-mark">C</div>'
        '<div class="brand-name">Campus</div>'
        '<div class="brand-sub">School management</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='color:#C3CFDA;font-size:.72rem;font-weight:750;letter-spacing:.15em;margin:0 0 .6rem .15rem;'>WORKSPACE</div>", unsafe_allow_html=True)
    page = st.radio(
        "Navigate",
        ["Overview", "Students", "Teachers", "Gradebook"],
        label_visibility="collapsed",
    )
    st.markdown(
        '<div class="sidebar-foot">A clear view of your school community.<br><br>'
        'Records are stored locally in <b>School_Management_Data.json</b>.</div>',
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# Overview
# -----------------------------------------------------------------------------
if page == "Overview":
    show_page_heading(
        "CAMPUS OVERVIEW",
        "School at a glance.",
        "A focused workspace for student records, faculty information, and academic progress.",
    )

    students = DATA["Students"]
    teachers = DATA["Teachers"]
    graded_students = [student for student in students if student.get("grade")]
    grade_count = sum(len(student.get("grade", {})) for student in students)
    school_average = (
        sum(student_average(student) for student in graded_students) / len(graded_students)
        if graded_students
        else 0
    )

    metric_cols = st.columns(4, gap="medium")
    with metric_cols[0]:
        metric_card("TOTAL STUDENTS", len(students), "Registered learners", "01")
    with metric_cols[1]:
        metric_card("FACULTY MEMBERS", len(teachers), "Registered teachers", "02")
    with metric_cols[2]:
        metric_card("GRADE ENTRIES", grade_count, "Subject marks recorded", "03")
    with metric_cols[3]:
        metric_card("CLASS AVERAGE", f"{school_average:.1f}%" if graded_students else "—", "Across students with grades", "04")

    st.markdown("<div class='section-rule'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.25, 0.75], gap="large")

    with left:
        st.markdown('<div class="section-title">Student directory</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">The latest student records in your database.</div>', unsafe_allow_html=True)
        if students:
            recent_students = students[-6:][::-1]
            st.dataframe(student_table_rows(recent_students), use_container_width=True, hide_index=True)
        else:
            st.markdown('<div class="empty-state">No students registered yet. Open <b>Students</b> to add your first record.</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-title">Faculty snapshot</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Teachers currently on record.</div>', unsafe_allow_html=True)
        if teachers:
            for teacher in teachers[-5:][::-1]:
                st.markdown(
                    f'<div class="surface" style="padding:.8rem 1rem;margin-bottom:.55rem;">'
                    f'<div style="color:#182536;font-weight:700;">{escape(str(teacher.get("name", "Unnamed teacher")))}</div>'
                    f'<div style="color:#596779;font-size:.82rem;margin-top:.15rem;">'
                    f'{escape(str(teacher.get("subject", "Subject not set")))} &nbsp;·&nbsp; ID {escape(str(teacher.get("empID", "—")))}</div></div>', 
                    unsafe_allow_html=True,
                )
        else:
            st.markdown('<div class="empty-state">No teacher records yet. Add faculty details from the <b>Teachers</b> section.</div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Students
# -----------------------------------------------------------------------------
elif page == "Students":
    show_page_heading(
        "STUDENT RECORDS",
        "Students",
        "Register learners, browse the student directory, and review individual academic records.",
    )

    register_tab, directory_tab, profile_tab = st.tabs(["Register student", "Directory", "Student profile"])

    with register_tab:
        st.markdown('<div class="section-title">New student registration</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Enter the student details below. Roll numbers must be unique.</div>', unsafe_allow_html=True)
        with st.form("student_registration_form", clear_on_submit=True):
            col1, col2 = st.columns(2, gap="large")
            with col1:
                student_name = st.text_input("Full name", placeholder="e.g. Ayesha Rahman")
                student_roll = st.text_input("Roll number", placeholder="e.g. STU-1024")
            with col2:
                student_age = st.number_input("Age", min_value=1, max_value=120, value=16, step=1)
                student_email = st.text_input("Email address", placeholder="name@example.com")
            submitted = st.form_submit_button("Register student", use_container_width=False)

        if submitted:
            if not all([student_name.strip(), student_roll.strip(), student_email.strip()]):
                st.error("Please complete all fields before registering the student.")
            elif not valid_email(student_email):
                st.error("Please enter a valid email address.")
            elif find_student_by_roll(student_roll):
                st.error("That roll number is already registered. Use a unique roll number.")
            else:
                DATA["Students"].append(
                    {
                        "name": student_name.strip(),
                        "Rollno": student_roll.strip(),
                        "age": int(student_age),
                        "email": student_email.strip(),
                        "grade": {},
                    }
                )
                save_data()
                st.success(f"{student_name.strip()} has been registered successfully.")

    with directory_tab:
        st.markdown('<div class="section-title">Student directory</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Search by student name, roll number, or email address.</div>', unsafe_allow_html=True)
        student_query = st.text_input("Search students", placeholder="Start typing a name, roll number, or email…", key="student_search")
        filtered_students = [
            student for student in DATA["Students"]
            if student_query.strip().casefold() in " ".join(
                [str(student.get("name", "")), str(student.get("Rollno", "")), str(student.get("email", ""))]
            ).casefold()
        ]
        if filtered_students:
            st.dataframe(student_table_rows(filtered_students), use_container_width=True, hide_index=True)
            st.caption(f"Showing {len(filtered_students)} of {len(DATA['Students'])} students.")
        else:
            st.info("No matching students found." if DATA["Students"] else "There are no student records yet.")

    with profile_tab:
        st.markdown('<div class="section-title">Student profile</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Select a learner to see their details and subject-wise marks.</div>', unsafe_allow_html=True)
        if DATA["Students"]:
            options = [f"{student.get('name', 'Unnamed')} · Roll {student.get('Rollno', '—')}" for student in DATA["Students"]]
            selected_label = st.selectbox("Choose student", options, key="student_profile_select")
            selected_index = options.index(selected_label)
            student = DATA["Students"][selected_index]
            profile_left, profile_right = st.columns([1.35, 0.65], gap="large")
            with profile_left:
                st.markdown(
                    f'<div class="surface"><div class="profile-name">{escape(str(student.get("name", "—")))}</div>'
                    f'<div class="profile-meta">Roll {escape(str(student.get("Rollno", "—")))} &nbsp;·&nbsp; Age {escape(str(student.get("age", "—")))}</div>'
                    f'<div class="profile-meta">{escape(str(student.get("email", "—")))}</div></div>', 
                    unsafe_allow_html=True,
                )
                st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
                grades = student.get("grade", {})
                if grades:
                    grade_rows = [{"Subject": subject, "Marks": float(marks), "Result": "Recorded"} for subject, marks in grades.items()]
                    st.dataframe(grade_rows, use_container_width=True, hide_index=True)
                else:
                    st.markdown('<div class="empty-state">No grades have been added for this student yet.</div>', unsafe_allow_html=True)
            with profile_right:
                st.markdown('<div class="section-caption">ACADEMIC SUMMARY</div>', unsafe_allow_html=True)
                average = student_average(student)
                metric_card("AVERAGE MARKS", f"{average:.1f}%" if grades else "—", f"Across {len(grades)} subject(s)", "A+")
                metric_card("SUBJECTS", len(grades), "Subjects with recorded marks", "∑")
        else:
            st.info("Register a student first to view their profile.")


# -----------------------------------------------------------------------------
# Teachers
# -----------------------------------------------------------------------------
elif page == "Teachers":
    show_page_heading(
        "FACULTY RECORDS",
        "Teachers",
        "Maintain faculty information and quickly find a teacher by name or employee ID.",
    )

    register_tab, directory_tab, profile_tab = st.tabs(["Register teacher", "Directory", "Teacher profile"])

    with register_tab:
        st.markdown('<div class="section-title">New teacher registration</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Add faculty contact details and their teaching subject.</div>', unsafe_allow_html=True)
        with st.form("teacher_registration_form", clear_on_submit=True):
            col1, col2 = st.columns(2, gap="large")
            with col1:
                teacher_name = st.text_input("Full name", placeholder="e.g. Arindam Sen")
                teacher_email = st.text_input("Email address", placeholder="name@example.com")
                teacher_id = st.text_input("Employee ID", placeholder="e.g. EMP-020")
            with col2:
                teacher_age = st.number_input("Age", min_value=18, max_value=120, value=30, step=1)
                teacher_subject = st.text_input("Teaching subject", placeholder="e.g. Mathematics")
            submitted = st.form_submit_button("Register teacher")

        if submitted:
            if not all([teacher_name.strip(), teacher_email.strip(), teacher_id.strip(), teacher_subject.strip()]):
                st.error("Please complete all fields before registering the teacher.")
            elif not valid_email(teacher_email):
                st.error("Please enter a valid email address.")
            elif find_teacher_by_id(teacher_id):
                st.error("That employee ID is already in use. Enter a unique ID.")
            else:
                DATA["Teachers"].append(
                    {
                        "name": teacher_name.strip(),
                        "email": teacher_email.strip(),
                        "age": int(teacher_age),
                        "subject": teacher_subject.strip(),
                        "empID": teacher_id.strip(),
                    }
                )
                save_data()
                st.success(f"{teacher_name.strip()} has been registered successfully.")

    with directory_tab:
        st.markdown('<div class="section-title">Faculty directory</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Search by teacher name, employee ID, email, or subject.</div>', unsafe_allow_html=True)
        teacher_query = st.text_input("Search teachers", placeholder="Start typing a name, ID, email, or subject…", key="teacher_search")
        filtered_teachers = [
            teacher for teacher in DATA["Teachers"]
            if teacher_query.strip().casefold() in " ".join(
                [str(teacher.get("name", "")), str(teacher.get("empID", "")), str(teacher.get("email", "")), str(teacher.get("subject", ""))]
            ).casefold()
        ]
        if filtered_teachers:
            st.dataframe(teacher_table_rows(filtered_teachers), use_container_width=True, hide_index=True)
            st.caption(f"Showing {len(filtered_teachers)} of {len(DATA['Teachers'])} teachers.")
        else:
            st.info("No matching teachers found." if DATA["Teachers"] else "There are no teacher records yet.")

    with profile_tab:
        st.markdown('<div class="section-title">Teacher profile</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">View a faculty member’s contact and employment details.</div>', unsafe_allow_html=True)
        if DATA["Teachers"]:
            options = [f"{teacher.get('name', 'Unnamed')} · ID {teacher.get('empID', '—')}" for teacher in DATA["Teachers"]]
            selected_label = st.selectbox("Choose teacher", options, key="teacher_profile_select")
            teacher = DATA["Teachers"][options.index(selected_label)]
            st.markdown(
                f'<div class="surface"><div class="profile-name">{escape(str(teacher.get("name", "—")))}</div>'
                f'<div class="profile-meta">Employee ID {escape(str(teacher.get("empID", "—")))} &nbsp;·&nbsp; Age {escape(str(teacher.get("age", "—")))}</div>'
                f'<div class="profile-meta">{escape(str(teacher.get("email", "—")))}</div>'
                f'<div style="height:.7rem"></div><div style="color:#536174;font-size:.78rem;font-weight:700;letter-spacing:.1em;">TEACHING SUBJECT</div>'
                f'<div style="color:#182536;font-size:1.05rem;font-weight:700;margin-top:.2rem;">{escape(str(teacher.get("subject", "—")))}</div></div>', 
                unsafe_allow_html=True,
            )
        else:
            st.info("Register a teacher first to view their profile.")


# -----------------------------------------------------------------------------
# Gradebook
# -----------------------------------------------------------------------------
else:
    show_page_heading(
        "ACADEMIC RECORDS",
        "Gradebook",
        "Add or update marks by student and subject. A student’s average is calculated automatically.",
    )

    add_tab, overview_tab = st.tabs(["Add / update marks", "Grade overview"])
    with add_tab:
        st.markdown('<div class="section-title">Record subject marks</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Entering marks for a subject that already exists will update the previous value.</div>', unsafe_allow_html=True)
        if DATA["Students"]:
            student_options = [f"{student.get('name', 'Unnamed')} · Roll {student.get('Rollno', '—')}" for student in DATA["Students"]]
            with st.form("grade_entry_form", clear_on_submit=False):
                chosen_student_label = st.selectbox("Student", student_options)
                grade_col1, grade_col2 = st.columns(2, gap="large")
                with grade_col1:
                    subject_name = st.text_input("Subject", placeholder="e.g. Mathematics")
                with grade_col2:
                    marks = st.number_input("Marks (0–100)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
                submitted = st.form_submit_button("Save marks")

            if submitted:
                if not subject_name.strip():
                    st.error("Enter a subject name before saving marks.")
                else:
                    chosen_student = DATA["Students"][student_options.index(chosen_student_label)]
                    chosen_student.setdefault("grade", {})[subject_name.strip()] = float(marks)
                    save_data()
                    st.success(
                        f"{subject_name.strip()} marks saved for {chosen_student.get('name', 'the student')}."
                    )
        else:
            st.info("You need to register at least one student before adding grades.")

    with overview_tab:
        st.markdown('<div class="section-title">Grade overview</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">A combined view of students with recorded marks.</div>', unsafe_allow_html=True)
        graded = [student for student in DATA["Students"] if student.get("grade")]
        if graded:
            grade_rows = []
            for student in graded:
                grades = student.get("grade", {})
                grade_rows.append(
                    {
                        "Student": student.get("name", "—"),
                        "Roll number": student.get("Rollno", "—"),
                        "Subjects": len(grades),
                        "Average": f"{student_average(student):.1f}%",
                        "Highest mark": f"{max(float(value) for value in grades.values()):.1f}",
                    }
                )
            st.dataframe(grade_rows, use_container_width=True, hide_index=True)
        else:
            st.info("No grade records yet. Add marks from the 'Add / update marks' tab.")

st.markdown(
    '<div style="border-top:1px solid #DCE3E9;margin-top:2.5rem;padding-top:1rem;'
    'display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#718093;font-size:.76rem;">'
    '<span>Campus · School Management</span><span>Local JSON storage · Your records stay in this project folder</span></div>',
    unsafe_allow_html=True,
)
