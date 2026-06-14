"""
pages/quiz.py - Interactive quiz generator
"""

import streamlit as st
from utils.ai_generator import generate_quiz


def render():
    st.markdown("""
    <div class="page-header">
        <div class="page-title">❓ Quiz Generator</div>
        <div class="page-subtitle">Test your understanding with AI-generated multiple choice questions</div>
    </div>
    """, unsafe_allow_html=True)

    if "document_text" not in st.session_state:
        st.markdown("""
        <div class="upload-zone">
            <div class="upload-icon">📄</div>
            <div class="upload-title">No document loaded</div>
            <div class="upload-sub">Go to Home & Upload to upload a PDF first</div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Quiz settings
    col1, col2, col3 = st.columns(3)
    with col1:
        num_questions = st.slider("Number of Questions", min_value=3, max_value=10, value=5)
    with col2:
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard", "Mixed"])
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        generate_btn = st.button("🎯 Generate Quiz", use_container_width=True)

    if generate_btn:
        with st.spinner(f"🤖 Generating {num_questions} {difficulty} questions..."):
            questions = generate_quiz(
                document_text=st.session_state["document_text"],
                num_questions=num_questions,
                difficulty=difficulty
            )
            if questions:
                st.session_state["quiz_questions"] = questions
                st.session_state["quiz_answers"] = {}
                st.session_state["quiz_submitted"] = False
                st.session_state["score"] = 0
                st.rerun()
            else:
                st.error("Could not generate quiz. Please try again.")

    # Display Quiz
    if "quiz_questions" in st.session_state and st.session_state["quiz_questions"]:
        questions = st.session_state["quiz_questions"]
        quiz_submitted = st.session_state.get("quiz_submitted", False)

        if not quiz_submitted:
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; margin: 20px 0;">
                <div style="font-family:'Syne',sans-serif; font-size:1.1rem; color:#f0f0ff;">
                    📝 {len(questions)} Questions
                </div>
                <div class="status-pill">⏱️ No time limit</div>
            </div>
            """, unsafe_allow_html=True)

        for i, q in enumerate(questions):
            is_answered = i in st.session_state.get("quiz_answers", {})
            selected = st.session_state.get("quiz_answers", {}).get(i)

            if quiz_submitted:
                correct = q.get("correct_answer", "")
                is_correct = selected == correct
                border_color = "rgba(0,255,135,0.3)" if is_correct else "rgba(255,100,100,0.3)"
                bg_color = "rgba(0,255,135,0.05)" if is_correct else "rgba(255,100,100,0.05)"
                result_icon = "✅" if is_correct else "❌"
            else:
                border_color = "rgba(255,255,255,0.08)"
                bg_color = "rgba(17,17,24,1)"
                result_icon = ""

            st.markdown(f"""
            <div class="quiz-card" style="border-color: {border_color}; background: {bg_color};">
                <div class="quiz-number">Question {i+1} of {len(questions)} {result_icon}</div>
                <div class="quiz-question">{q.get('question', '')}</div>
            </div>
            """, unsafe_allow_html=True)

            options = q.get("options", [])
            correct_answer = q.get("correct_answer", "")

            if not quiz_submitted:
                choice = st.radio(
                    f"q{i}",
                    options,
                    key=f"radio_{i}",
                    label_visibility="collapsed"
                )
                if choice:
                    if "quiz_answers" not in st.session_state:
                        st.session_state["quiz_answers"] = {}
                    st.session_state["quiz_answers"][i] = choice
            else:
                # Show results
                for opt in options:
                    if opt == correct_answer:
                        st.markdown(f"""
                        <div style="background:rgba(0,255,135,0.1); border:1px solid rgba(0,255,135,0.3); 
                             border-radius:8px; padding:10px 14px; margin:4px 0; color:#00ff87;">
                            ✓ {opt}
                        </div>
                        """, unsafe_allow_html=True)
                    elif opt == selected and selected != correct_answer:
                        st.markdown(f"""
                        <div style="background:rgba(255,100,100,0.1); border:1px solid rgba(255,100,100,0.3); 
                             border-radius:8px; padding:10px 14px; margin:4px 0; color:#ff6b6b;">
                            ✗ {opt}
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); 
                             border-radius:8px; padding:10px 14px; margin:4px 0; color:#8888aa;">
                            {opt}
                        </div>
                        """, unsafe_allow_html=True)

                # Explanation
                if q.get("explanation"):
                    st.markdown(f"""
                    <div style="background:rgba(0,212,255,0.07); border:1px solid rgba(0,212,255,0.15); 
                         border-radius:10px; padding:14px; margin:10px 0; color:#a0c0d0; font-size:0.88rem;">
                        💡 <strong>Explanation:</strong> {q['explanation']}
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

        # Submit / Retry buttons
        col1, col2, col3 = st.columns([2, 2, 2])

        if not quiz_submitted:
            with col2:
                answered_count = len(st.session_state.get("quiz_answers", {}))
                if st.button(f"Submit Quiz ({answered_count}/{len(questions)} answered)", use_container_width=True):
                    # Calculate score
                    answers = st.session_state.get("quiz_answers", {})
                    score = sum(
                        1 for i, q in enumerate(questions)
                        if answers.get(i) == q.get("correct_answer")
                    )
                    st.session_state["score"] = score
                    st.session_state["quiz_submitted"] = True
                    st.rerun()
        else:
            # Show score
            score = st.session_state.get("score", 0)
            total = len(questions)
            pct = int(score / total * 100)

            grade = "🏆 Excellent!" if pct >= 80 else "👍 Good Job!" if pct >= 60 else "📚 Keep Studying!"

            st.markdown(f"""
            <div style="text-align:center; padding:30px; background:var(--bg-card); border-radius:16px; 
                 border: 1px solid rgba(0,212,255,0.2); margin: 20px 0;">
                <div style="font-size:3rem;">{grade.split()[0]}</div>
                <div style="font-family:'Syne',sans-serif; font-size:2.5rem; font-weight:800; 
                     background:linear-gradient(135deg,#00d4ff,#7c3aed); -webkit-background-clip:text; 
                     -webkit-text-fill-color:transparent; margin: 10px 0;">
                    {score}/{total}  ({pct}%)
                </div>
                <div style="color:#8888aa;">{grade.split(' ', 1)[1] if ' ' in grade else grade}</div>
            </div>
            """, unsafe_allow_html=True)

            with col2:
                if st.button("🔄 New Quiz", use_container_width=True):
                    for key in ["quiz_questions", "quiz_answers", "quiz_submitted", "score"]:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()
