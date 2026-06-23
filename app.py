import streamlit as st
from database import cursor, conn
from ai_helper import ask_ai

st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Study Assistant")

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(
    [
        "🤖 AI Chat",
        "✅ Task Manager",
        "📝 Notes Summarizer",
        "❓ Quiz Generator",
        "📅 Timetable Planner",
        "📄 PDF Summarizer",
        "💾 Chat History",
        "📊 Dashboard"
    ]
)

# ---------------- AI CHAT ----------------
with tab1:

    st.subheader("Ask AI Anything")

    question = st.text_input("Enter your question")

    if st.button("Ask AI"):

        if question:

            with st.spinner("Thinking..."):

                answer = ask_ai(question)

                cursor.execute(
                    "INSERT INTO chat_history(question, answer) VALUES (?, ?)",
                    (question, answer)
                )

                conn.commit()

            st.success("Answer")

            st.write(answer)


# ---------------- TASK MANAGER ----------------

with tab2:

    st.subheader("Task Manager")

    task = st.text_input("Enter Task")

    if st.button("Add Task"):

        if task:

            cursor.execute(
                "INSERT INTO tasks(task, deadline, status) VALUES (?, ?, ?)",
                (task, "Not Set", "Pending")
            )

            conn.commit()

            st.success("Task Added!")

    st.write("### Your Tasks")

    cursor.execute("SELECT * FROM tasks")

tasks = cursor.fetchall()

for t in tasks:

    col1, col2 = st.columns([4, 1])

    with col1:
        st.write(
            f"ID: {t[0]} | {t[1]} | {t[3]}"
        )

    with col2:

        if t[3] == "Pending":

            if st.button(
                f"Complete {t[0]}",
                key=f"complete_{t[0]}"
            ):

                cursor.execute(
                    """
                    UPDATE tasks
                    SET status='Completed'
                    WHERE id=?
                    """,
                    (t[0],)
                )

                conn.commit()

                st.rerun()

# ---------------- NOTES SUMMARIZER ----------------

with tab3:

    st.subheader("📝 Notes Summarizer")

    notes = st.text_area(
        "Paste your notes here",
        height=250
    )

    if st.button("Generate Summary"):

        if notes:

            with st.spinner("Generating Summary..."):

                summary = ask_ai(
                    f"""
                    Summarize the following notes
                    in easy points for students:

                    {notes}
                    """
                )

            st.success("Summary Generated")

            st.write(summary)        
# ---------------- QUIZ GENERATOR ----------------

with tab4:

    st.subheader("❓ Quiz Generator")

    quiz_notes = st.text_area(
        "Enter notes for quiz generation",
        height=250
    )

    if st.button("Generate Quiz"):

        if quiz_notes:

            with st.spinner("Generating Quiz..."):

                quiz = ask_ai(
                    f"""
                    Create 5 multiple choice questions (MCQs)
                    from these notes.

                    Give answers at the end.

                    Notes:
                    {quiz_notes}
                    """
                )

            st.success("Quiz Generated")

            st.write(quiz)     
# ---------------- TIMETABLE PLANNER ----------------

with tab5:

    st.subheader("📅 AI Timetable Planner")

    subjects = st.text_area(
        "Enter subjects (comma separated)",
        placeholder="Python, DBMS, DSA, Java"
    )

    hours = st.number_input(
        "Study Hours Per Day",
        min_value=1,
        max_value=15,
        value=4
    )

    if st.button("Generate Timetable"):

        if subjects:

            with st.spinner("Creating timetable..."):

                timetable = ask_ai(
                    f"""
                    Create a detailed daily study timetable.

                    Subjects: {subjects}

                    Available study hours:
                    {hours} hours per day

                    Make timetable in a clean table format.
                    """
                )

            st.success("Timetable Generated")

            st.write(timetable)                   
import PyPDF2

# ---------------- PDF SUMMARIZER ----------------

with tab6:

    st.subheader("📄 PDF Summarizer")

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        pdf_reader = PyPDF2.PdfReader(uploaded_file)

        text = ""

        for page in pdf_reader.pages:
            text += page.extract_text()

        st.success("PDF Uploaded Successfully!")

        if st.button("Summarize PDF"):

            with st.spinner("Reading PDF..."):

                summary = ask_ai(
                    f"""
                    Summarize these notes in easy points:

                    {text[:10000]}
                    """
                )

            st.write(summary)        
# ---------------- CHAT HISTORY ----------------

with tab7:

    st.subheader("💾 Previous Chats")

    cursor.execute("""
    SELECT question, answer
    FROM chat_history
    ORDER BY id DESC
    """)

    chats = cursor.fetchall()

    if chats:

        for q, a in chats:

            st.markdown(f"**Question:** {q}")

            st.markdown(f"**Answer:** {a}")

            st.divider()

    else:

        st.info("No chat history found.")                
# ---------------- DASHBOARD ----------------

with tab8:

    st.subheader("📊 Study Dashboard")

    # Total Tasks
    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    # Pending Tasks
    cursor.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='Pending'"
    )
    pending_tasks = cursor.fetchone()[0]

    # Completed Tasks
    cursor.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='Completed'"
    )
    completed_tasks = cursor.fetchone()[0]

    # Progress %
    if total_tasks > 0:
        progress = (completed_tasks / total_tasks) * 100
    else:
        progress = 0

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Tasks", total_tasks)

    with col2:
        st.metric("Completed", completed_tasks)

    with col3:
        st.metric("Pending", pending_tasks)

    st.write("### Progress")

    st.progress(progress / 100)

    st.write(f"{progress:.1f}% Completed")        