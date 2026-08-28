import streamlit as st
import json
import os
from datetime import date, timedelta

# =========================================================
# APP SETTINGS
# =========================================================

st.set_page_config(
    page_title="NEET Study Tracker",
    page_icon="🩺",
    layout="wide"
)

DATA_FILE = "neet_data.json"

# Change this when official NEET 2027 date is announced
NEET_DATE = date(2027, 5, 2)


# =========================================================
# DATA
# =========================================================

def default_data():
    return {
        "profile": {
            "name": "Student",
            "daily_goal": 10
        },
        "daily_records": [],
        "study_plans": [],
        "mock_tests": [],
        "chapters": {
            "Physics": {},
            "Chemistry": {},
            "Biology": {}
        },
        "revisions": [],
        "motivation": "Believe in yourself and stay consistent."
    }


def load_data():

    if os.path.exists(DATA_FILE):

        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)

            # Add missing sections if an old data file exists
            default = default_data()

            for key in default:

                if key not in data:
                    data[key] = default[key]

            return data

        except:
            return default_data()

    return default_data()


def save_data(data):

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


data = load_data()
# =========================================================
# FIRST TIME PROFILE SETUP
# =========================================================

if data["profile"]["name"] == "Student":

    st.title("🩺 Welcome to NEET Study Tracker")

    st.subheader("👤 Create Your Profile")

    st.write(
        "Set up your profile before starting your NEET journey."
    )

    student_name = st.text_input(
        "Enter your name",
        placeholder="Example: Rahul"
    )

    daily_goal = st.number_input(
        "Daily Study Goal (hours)",
        min_value=1.0,
        max_value=24.0,
        value=10.0,
        step=0.5
    )

    if st.button(
        "🚀 Start My NEET Journey",
        use_container_width=True
    ):

        if student_name.strip():

            data["profile"]["name"] = student_name.strip()

            data["profile"]["daily_goal"] = daily_goal

            save_data(data)

            st.success(
                f"🎉 Welcome {student_name}! Your profile is ready."
            )

            st.rerun()

        else:

            st.error(
                "Please enter your name."
            )

    st.stop()
    


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_total_hours():

    return sum(
        record["total_hours"]
        for record in data["daily_records"]
    )


def get_total_questions():

    return sum(
        record["questions"]
        for record in data["daily_records"]
    )


def get_total_correct():

    return sum(
        record["correct"]
        for record in data["daily_records"]
    )


def get_accuracy():

    questions = get_total_questions()
    correct = get_total_correct()

    if questions == 0:
        return 0

    return (correct / questions) * 100


def get_streak():

    dates = set(
        record["date"]
        for record in data["daily_records"]
    )

    streak = 0
    current_day = date.today()

    while str(current_day) in dates:

        streak += 1
        current_day -= timedelta(days=1)

    return streak


# =========================================================
# DAY / NIGHT MODE
# =========================================================

st.sidebar.title("🩺 NEET Tracker")

dark_mode = st.sidebar.toggle(
    "🌙 Night Mode",
    value=False
)

if dark_mode:

    st.markdown(
        """
        <style>

        .stApp {
            background-color: #121212;
            color: white;
        }

        [data-testid="stSidebar"] {
            background-color: #1e1e1e;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

else:

    st.markdown(
        """
        <style>

        .stApp {
            background-color: #ffffff;
            color: black;
        }

        [data-testid="stSidebar"] {
            background-color: #f5f5f5;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# SIDEBAR
# =========================================================

menu = st.sidebar.radio(
    "Go to",
    [
        "🏠 Dashboard",
        "📅 Study Planner",
        "📚 Daily Study",
        "📖 Chapter Tracker",
        "📝 Mock Tests",
        "🔄 Revision Tracker",
        "📊 Analytics",
        "🔥 Streak",
        "⏳ NEET Countdown",
        "💡 Motivation",
        "📁 My Documents",
        "⚙️ Settings"
    ]
)


# =========================================================
# 1. DASHBOARD
# =========================================================

if menu == "🏠 Dashboard":

    name = data["profile"]["name"]

    st.title("🩺 NEET Study Tracker")

    st.subheader(f"Welcome, {name}! 👋")

    st.write(
        "Stay consistent. Every hour of focused preparation matters."
    )

    st.divider()

    # Statistics

    total_hours = get_total_hours()
    total_questions = get_total_questions()
    accuracy = get_accuracy()

    if data["mock_tests"]:

        best_score = max(
            test["total"]
            for test in data["mock_tests"]
        )

    else:

        best_score = 0


    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📚 Study Hours",
        f"{total_hours:.1f}"
    )

    col2.metric(
        "📝 Questions",
        total_questions
    )

    col3.metric(
        "🎯 Accuracy",
        f"{accuracy:.1f}%"
    )

    col4.metric(
        "🏆 Best Mock",
        f"{best_score}/720"
    )

    st.divider()

    # Today's progress

    st.subheader("🎯 Today's Progress")

    today = str(date.today())

    today_record = None

    for record in data["daily_records"]:

        if record["date"] == today:
            today_record = record
            break

    daily_goal = data["profile"]["daily_goal"]

    if today_record:

        today_hours = today_record["total_hours"]

        progress = min(
            today_hours / daily_goal,
            1.0
        )

        st.progress(progress)

        st.write(
            f"**{today_hours:.1f} / {daily_goal:.1f} hours**"
        )

        if today_hours >= daily_goal:

            st.success(
                "🔥 Daily goal completed!"
            )

        else:

            st.info(
                f"{daily_goal - today_hours:.1f} hours remaining."
            )

    else:

        st.info(
            "No study record added for today yet."
        )

    st.divider()

    # Subjects

    st.subheader("📚 Subject-wise Study")

    physics = sum(
        r["physics"]
        for r in data["daily_records"]
    )

    chemistry = sum(
        r["chemistry"]
        for r in data["daily_records"]
    )

    biology = sum(
        r["biology"]
        for r in data["daily_records"]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "⚡ Physics",
        f"{physics:.1f} hrs"
    )

    col2.metric(
        "🧪 Chemistry",
        f"{chemistry:.1f} hrs"
    )

    col3.metric(
        "🧬 Biology",
        f"{biology:.1f} hrs"
    )


# =========================================================
# 2. STUDY PLANNER
# =========================================================

elif menu == "📅 Study Planner":

    st.title("📅 Daily Study Planner")

    st.write(
        "Create your study schedule for today."
    )

    st.divider()

    number = st.number_input(
        "Number of study sessions",
        min_value=1,
        max_value=10,
        value=4
    )

    sessions = []

    for i in range(number):

        st.subheader(
            f"📚 Session {i + 1}"
        )

        col1, col2 = st.columns(2)

        with col1:

            subject = st.selectbox(
                "Subject",
                [
                    "Physics",
                    "Chemistry",
                    "Biology"
                ],
                key=f"subject_{i}"
            )

        with col2:

            topic = st.text_input(
                "Chapter / Topic",
                placeholder="Example: Electrostatics",
                key=f"topic_{i}"
            )

        col3, col4 = st.columns(2)

        with col3:

            start = st.time_input(
                "Start Time",
                key=f"start_{i}"
            )

        with col4:

            end = st.time_input(
                "End Time",
                key=f"end_{i}"
            )

        task = st.text_input(
            "Task",
            placeholder="Lecture / NCERT / Questions / Revision",
            key=f"task_{i}"
        )

        sessions.append(
            {
                "subject": subject,
                "topic": topic,
                "start": str(start),
                "end": str(end),
                "task": task,
                "completed": False
            }
        )

        st.divider()

    if st.button(
        "💾 Save Today's Plan",
        use_container_width=True
    ):

        plan = {
            "date": str(date.today()),
            "sessions": sessions
        }

        data["study_plans"].append(plan)

        save_data(data)

        st.success(
            "✅ Today's study plan saved!"
        )

    # Show latest plan

    if data["study_plans"]:

        latest = data["study_plans"][-1]

        st.subheader("📋 Saved Plan")

        for i, session in enumerate(
            latest["sessions"]
        ):

            st.write(
                f"**{i + 1}. {session['subject']}** — "
                f"{session['topic']}"
            )

            st.write(
                f"🕐 {session['start']} → "
                f"{session['end']}"
            )

            st.write(
                f"📝 {session['task']}"
            )

            st.divider()


# =========================================================
# 3. DAILY STUDY
# =========================================================

elif menu == "📚 Daily Study":

    st.title("📚 Daily Study")

    st.write(
        "Record today's actual study performance."
    )

    st.divider()

    today = str(date.today())

    with st.form("daily_form"):

        col1, col2, col3 = st.columns(3)

        physics = col1.number_input(
            "⚡ Physics Hours",
            min_value=0.0,
            max_value=24.0,
            step=0.5
        )

        chemistry = col2.number_input(
            "🧪 Chemistry Hours",
            min_value=0.0,
            max_value=24.0,
            step=0.5
        )

        biology = col3.number_input(
            "🧬 Biology Hours",
            min_value=0.0,
            max_value=24.0,
            step=0.5
        )

        # -------------------------------------------------
        # QUESTION TRACKING
        # -------------------------------------------------

        st.subheader("📝 Question Practice")

        col1, col2, col3 = st.columns(3)

        question_target = col1.number_input(
            "🎯 Question Target",
            min_value=0,
            step=1
        )

        questions = col2.number_input(
            "📝 Questions Attempted",
            min_value=0,
            step=1
        )

        correct = col3.number_input(
            "✅ Questions Correct",
            min_value=0,
            step=1
        )

        submit = st.form_submit_button(
            "💾 Save Today's Progress"
        )

    if submit:

        if correct > questions:

            st.error(
                "Correct questions cannot be greater than attempted questions."
            )

        else:

            total_hours = (
                physics +
                chemistry +
                biology
            )

            # Accuracy
            if questions > 0:

                accuracy = (
                    correct / questions
                ) * 100

            else:

                accuracy = 0

            # Question target progress
            if question_target > 0:

                target_progress = (
                    questions / question_target
                ) * 100

            else:

                target_progress = 0

            record = {
                "date": today,
                "physics": physics,
                "chemistry": chemistry,
                "biology": biology,
                "total_hours": total_hours,

                "question_target": question_target,
                "questions": questions,
                "correct": correct,

                "accuracy": round(
                    accuracy,
                    2
                ),

                "target_progress": round(
                    target_progress,
                    2
                )
            }

            # -------------------------------------------------
            # Replace today's record if it already exists
            # -------------------------------------------------

            found = False

            for i, old_record in enumerate(
                data["daily_records"]
            ):

                if old_record["date"] == today:

                    data["daily_records"][i] = record
                    found = True
                    break

            if not found:

                data["daily_records"].append(
                    record
                )

            save_data(data)

            st.success(
                "✅ Today's progress saved!"
            )

            # -------------------------------------------------
            # SHOW TODAY'S QUESTION SUMMARY
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "📊 Today's Question Performance"
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "🎯 Target",
                question_target
            )

            col2.metric(
                "📝 Attempted",
                questions
            )

            col3.metric(
                "✅ Correct",
                correct
            )

            col4.metric(
                "🎯 Accuracy",
                f"{accuracy:.1f}%"
            )

            st.progress(
                min(
                    target_progress / 100,
                    1.0
                )
            )

            st.write(
                f"**Question Target Progress: "
                f"{target_progress:.1f}%**"
            )


# =========================================================
# 4. CHAPTER TRACKER
# =========================================================

elif menu == "📖 Chapter Tracker":

    st.title("📖 Chapter Tracker")

    st.write(
        "Track completed and pending chapters."
    )

    subject = st.selectbox(
        "Select Subject",
        [
            "Physics",
            "Chemistry",
            "Biology"
        ]
    )

    chapter = st.text_input(
        "Enter Chapter Name",
        placeholder="Example: Thermodynamics"
    )

    status = st.selectbox(
        "Status",
        [
            "Pending",
            "In Progress",
            "Completed"
        ]
    )

    if st.button(
        "💾 Save Chapter"
    ):

        if chapter:

            data["chapters"][subject][chapter] = status

            save_data(data)

            st.success(
                f"✅ {chapter} saved!"
            )

        else:

            st.error(
                "Please enter a chapter name."
            )


    st.divider()

    st.subheader(
        f"📚 {subject} Chapters"
    )

    chapters = data["chapters"][subject]

    if chapters:

        for chapter_name, chapter_status in chapters.items():

            if chapter_status == "Completed":

                st.success(
                    f"✅ {chapter_name} — Completed"
                )

            elif chapter_status == "In Progress":

                st.info(
                    f"🔄 {chapter_name} — In Progress"
                )

            else:

                st.warning(
                    f"⏳ {chapter_name} — Pending"
                )

    else:

        st.info(
            "No chapters added yet."
        )


# =========================================================
# 5. MOCK TESTS
# =========================================================

elif menu == "📝 Mock Tests":

    st.title("📝 Mock Test Tracker")

    st.write(
        "Record and analyse your mock test scores."
    )

    st.divider()

    with st.form("mock_form"):

        name = st.text_input(
            "Test Name",
            placeholder="Example: Full Syllabus Test 1"
        )

        test_date = st.date_input(
            "Test Date",
            value=date.today()
        )

        col1, col2, col3 = st.columns(3)

        physics = col1.number_input(
            "⚡ Physics",
            min_value=0,
            max_value=180
        )

        chemistry = col2.number_input(
            "🧪 Chemistry",
            min_value=0,
            max_value=180
        )

        biology = col3.number_input(
            "🧬 Biology",
            min_value=0,
            max_value=360
        )

        submit = st.form_submit_button(
            "💾 Save Mock Test"
        )

    if submit:

        if name:

            total = (
                physics +
                chemistry +
                biology
            )

            test = {
                "name": name,
                "date": str(test_date),
                "physics": physics,
                "chemistry": chemistry,
                "biology": biology,
                "total": total,
                "experience": ""
            }

            data["mock_tests"].append(
                test
            )

            save_data(data)

            st.success(
                f"✅ Test saved: {total}/720"
            )

        else:

            st.error(
                "Please enter the test name."
            )


    st.divider()

    st.subheader(
        "📋 Previous Tests"
    )

    for i, test in enumerate(
        reversed(data["mock_tests"])
    ):

        st.write(
            f"**{test['name']}** | "
            f"{test['date']} | "
            f"**{test['total']}/720**"
        )

        # -------------------------------------------------
        # TEST EXPERIENCE
        # -------------------------------------------------

        with st.expander("📝 Share Test Experience"):

            experience_key = f"experience_{i}"

            experience = st.text_area(
                "How was your test experience?",
                value=test.get("experience", ""),
                placeholder=(
                    "Write about the difficulty of the test, "
                    "time management, mistakes, questions you "
                    "found difficult, and what you learned..."
                ),
                height=180,
                key=experience_key
            )

            word_count = len(
                experience.split()
            )

            st.caption(
                f"{word_count} / 500 words"
            )

            if word_count > 500:

                st.error(
                    "❌ Please keep your experience within 500 words."
                )

            if st.button(
                "💾 Save Experience",
                key=f"save_exp_{i}"
            ):

                if word_count <= 500:

                    # Original test index
                    original_index = (
                        len(data["mock_tests"]) - 1 - i
                    )

                    data["mock_tests"][
                        original_index
                    ]["experience"] = experience

                    save_data(data)

                    st.success(
                        "✅ Test experience saved!"
                    )

                else:

                    st.error(
                        "❌ Experience cannot exceed 500 words."
                    )

        st.divider()

# =========================================================
# 6. REVISION TRACKER
# =========================================================

elif menu == "🔄 Revision Tracker":

    st.title("🔄 Revision Tracker")

    st.write(
        "Keep track of your 1st, 2nd and 3rd revisions."
    )

    subject = st.selectbox(
        "Subject",
        [
            "Physics",
            "Chemistry",
            "Biology"
        ]
    )

    chapter = st.text_input(
        "Chapter",
        placeholder="Example: Genetics"
    )

    revision = st.selectbox(
        "Revision Number",
        [
            "1st Revision",
            "2nd Revision",
            "3rd Revision"
        ]
    )

    revision_date = st.date_input(
        "Revision Date",
        value=date.today()
    )

    if st.button(
        "💾 Save Revision"
    ):

        if chapter:

            revision_record = {
                "subject": subject,
                "chapter": chapter,
                "revision": revision,
                "date": str(revision_date)
            }

            data["revisions"].append(
                revision_record
            )

            save_data(data)

            st.success(
                "✅ Revision saved!"
            )

        else:

            st.error(
                "Please enter a chapter."
            )


    st.divider()

    st.subheader(
        "📋 Revision History"
    )

    for revision in reversed(
        data["revisions"]
    ):

        st.write(
            f"**{revision['subject']}** — "
            f"{revision['chapter']} — "
            f"{revision['revision']} — "
            f"{revision['date']}"
        )


# =========================================================
# 7. ANALYTICS
# =========================================================

elif menu == "📊 Analytics":

    st.title("📊 Analytics")

    records = data["daily_records"]

    if not records:

        st.info(
            "Add daily study records to see analytics."
        )

    else:

        st.subheader(
            "📚 Daily Study Hours"
        )

        study_chart = {
            record["date"]: record["total_hours"]
            for record in records
        }

        st.line_chart(
            study_chart
        )


        st.subheader(
            "📊 Subject-wise Study Hours"
        )

        subject_chart = {

            "Physics":
            sum(
                r["physics"]
                for r in records
            ),

            "Chemistry":
            sum(
                r["chemistry"]
                for r in records
            ),

            "Biology":
            sum(
                r["biology"]
                for r in records
            )
        }

        st.bar_chart(
            subject_chart
        )


        if data["mock_tests"]:

            st.subheader(
                "📝 Mock Test Scores"
            )

            test_chart = {
                test["name"]: test["total"]
                for test in data["mock_tests"]
            }

            st.line_chart(
                test_chart
            )


# =========================================================
# 8. STREAK
# =========================================================

elif menu == "🔥 Streak":

    st.title("🔥 Study Streak")

    streak = get_streak()

    st.metric(
        "Current Study Streak",
        f"🔥 {streak} days"
    )

    if streak == 0:

        st.info(
            "Start studying today to begin your streak!"
        )

    elif streak < 7:

        st.info(
            "Good start! Try to reach a 7-day streak."
        )

    elif streak < 30:

        st.success(
            "🔥 Excellent consistency! Keep going!"
        )

    else:

        st.success(
            "🏆 Amazing! You're building a powerful habit!"
        )


# =========================================================
# 9. NEET COUNTDOWN
# =========================================================

elif menu == "⏳ NEET Countdown":

    st.title("⏳ NEET Countdown")

    today = date.today()

    days_left = (
        NEET_DATE - today
    ).days

    if days_left > 0:

        st.metric(
            "Days Remaining",
            f"{days_left} days"
        )

        st.info(
            f"📅 NEET Exam Date: "
            f"{NEET_DATE.strftime('%d %B %Y')}"
        )

    elif days_left == 0:

        st.success(
            "🔥 Today is NEET Day! All the best!"
        )

    else:

        st.warning(
            "The selected NEET date has passed."
        )


# =========================================================
# 10. MOTIVATION
# =========================================================

elif menu == "💡 Motivation":

    st.title("💡 Daily Motivation")

    quotes = [

        "Success is the sum of small efforts repeated every day.",

        "Don't study because you have to. Study because you have a dream.",

        "Consistency beats motivation.",

        "One more chapter. One more question. One step closer.",

        "Your future self will thank you for studying today.",

        "Stay focused. Your NEET dream is worth the effort."

    ]

    import random

    if st.button(
        "✨ Give Me Motivation"
    ):

        quote = random.choice(
            quotes
        )

        st.success(
            f"💬 {quote}"
        )

    st.divider()

    st.subheader(
        "📌 Your Reminder"
    )

    st.write(
        data["motivation"]
    )

    # =========================================================
# 11. MY DOCUMENTS
# =========================================================

elif menu == "📁 My Documents":

    st.title("📁 My Documents")

    st.write(
        "Save your important PDFs and images in one place."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload PDF or Image",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:

        st.success(
            f"✅ Selected: {uploaded_file.name}"
        )

        if st.button(
            "💾 Save Document",
            use_container_width=True
        ):

            os.makedirs("documents", exist_ok=True)

            file_path = os.path.join(
                "documents",
                uploaded_file.name
            )

            with open(file_path, "wb") as file:
                file.write(uploaded_file.getbuffer())

            st.success(
                "✅ Document saved successfully!"
            )

    st.divider()

    st.subheader("📂 Saved Documents")

    if os.path.exists("documents"):

        files = os.listdir("documents")

        if files:

            for file_name in files:

                file_path = os.path.join(
                    "documents",
                    file_name
                )

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(f"📄 {file_name}")

                with col2:

                    with open(file_path, "rb") as file:

                        st.download_button(
                            "⬇️ Download",
                            file,
                            file_name=file_name,
                            key=f"download_{file_name}"
                        )

        else:

            st.info(
                "No documents saved yet."
            )

    else:

        st.info(
            "No documents saved yet."
        )


# =========================================================
# 12. SETTINGS
# =========================================================

elif menu == "⚙️ Settings":

    st.title("⚙️ Settings")

    st.subheader(
        "👤 Student Profile"
    )

    new_name = st.text_input(
        "Student Name",
        value=data["profile"]["name"]
    )

    new_goal = st.number_input(
        "Daily Study Goal (hours)",
        min_value=1.0,
        max_value=24.0,
        value=float(
            data["profile"]["daily_goal"]
        ),
        step=0.5
    )

    reminder = st.text_area(
        "Personal Reminder",
        value=data["motivation"]
    )

    if st.button(
        "💾 Save Settings"
    ):

        data["profile"]["name"] = new_name

        data["profile"]["daily_goal"] = new_goal

        data["motivation"] = reminder

        save_data(data)

        st.success(
            "✅ Settings saved!"
        )


# =========================================================
# FOOTER
# =========================================================

st.sidebar.divider()

st.sidebar.caption(
    "Made by mohit with ❤️ for NEET aspirants. "
)