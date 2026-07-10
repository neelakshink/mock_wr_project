import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()



st.set_page_config(page_title="AI Interviewer")
st.title("🤖 AI HR Interviewer")


RUDE_WORDS = [
    "idiot", "stupid", "shut up", "dumb", "bloody",
    "bastard", "shit", "fuck",
    "madarchod", "bhosdike", "chutiya",
    "gandu", "bc", "mc"
]

def rude(text):
    text = text.lower()
    return any(word in text for word in RUDE_WORDS)


if "started" not in st.session_state:
    st.session_state.started = False

if "history" not in st.session_state:
    st.session_state.history = ""

if "abuse" not in st.session_state:
    st.session_state.abuse = 0


if not st.session_state.started:

    name = st.text_input("Full Name")
    role = st.text_input("Job Role")

    exp = st.selectbox(
        "Experience",
        [
            "Fresher",
            "1 Year",
            "2 Years",
            "3 Years",
            "4+ Years"
        ]
    )

    resume = st.file_uploader(
        "Upload Resume (Optional)",
        type=["pdf", "docx", "txt"]
    )

    if st.button("Start Interview"):

        if name.strip() == "" or role.strip() == "":
            st.warning("Please enter Name and Job Role.")
            st.stop()

        prompt = f"""
You are a Senior Technical HR Interviewer.

Candidate Details

Name : {name}

Role : {role}

Experience : {exp}

Rules

- Behave like a real HR interviewer.
- Speak naturally.
- Be friendly.
- Be professional.
- Ask ONLY one question.
- Never ask multiple questions.
- Never reveal score.
- Wait for candidate answer.
- Remember previous conversation.

Interview Flow

Start with greeting.

Introduce yourself.

Then ask

Tell me about yourself.

Then continue with

Education

Experience

Internships

Projects

Skills

Whenever candidate talks about a project,
ask deep questions.

Examples

Why did you choose this project?

Why this technology?

Why not another technology?

What challenges did you face?

Architecture?

Deployment?

Contribution?

How would you improve it?

If candidate is rude,

Say politely

"I'm your HR interviewer. Please maintain professional communication."

Never argue.

Never become rude.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7
        )

        st.session_state.history = (
            "Interviewer: "
            + response.choices[0].message.content
            + "\n"
        )

        st.session_state.started = True

        st.rerun()

# -----------------------------
# INTERVIEW
# -----------------------------
else:

    st.subheader("Interview")

    st.text(st.session_state.history)

    ans = st.text_area("Your Answer")

    if st.button("Submit Answer"):

        # -----------------------------
        # RUDE LANGUAGE
        # -----------------------------
        if rude(ans):

            st.session_state.abuse += 1

            if st.session_state.abuse >= 3:

                st.session_state.history += f"""

Candidate: {ans}

Interviewer:

I'm ending this interview because professional communication is expected in every workplace.

Thank you for your time.
"""

                st.rerun()

            else:

                st.session_state.history += f"""

Candidate: {ans}

Interviewer:

I'm your HR interviewer.

Please maintain professional communication.

Now tell me about your previous project and explain why you selected that technology.
"""

                st.rerun()

        # -----------------------------
        # PROMPT
        # -----------------------------
        prompt = f"""
Continue this interview.

Conversation

{st.session_state.history}

Candidate

{ans}

Instructions

Evaluate internally.

Do NOT reveal score.

Ask ONLY one next question.

If candidate mentioned a project,

keep asking

Why this technology?

Why not another technology?

Architecture?

Challenges?

Contribution?

Deployment?

Scalability?

Testing?

Team size?

Responsibilities?

If enough project discussion is complete,

move naturally to another topic.

Behave exactly like a real HR interviewer.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7
        )

        st.session_state.history += (
            f"\nCandidate: {ans}\n"
            f"Interviewer: {response.choices[0].message.content}\n"
        )

        st.rerun()
