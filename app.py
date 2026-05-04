import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(
    page_title="AI Communication Assistant",
    page_icon="📬",
    layout="centered"
)

# -----------------------------
# LOAD API KEY
# -----------------------------
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except Exception:
        st.error("❌ OpenAI API key not found. Add it to .env or .streamlit/secrets.toml")
        st.stop()

client = OpenAI(api_key=api_key)


# -----------------------------
# AI FUNCTIONS
# -----------------------------
def detect_email_intent(email_text):
    prompt = f"""
Classify this message into ONE category only:

- customer_support
- scheduling
- general_admin
- other

Message:
{email_text}

Return only the category name.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return response.choices[0].message.content.strip().lower()


def customer_support_analysis(email_text):
    prompt = f"""
You are an AI assistant for customer support teams.

Analyse the email below and return the result in this exact structure:

### Email Type
State the type of customer support email.

### Priority
Low, Medium, or High.

### Short Summary
Summarise the issue in 1-2 lines.

### Key Details
List important details from the email.

### Suggested Action
Explain what the support team should do next.

### Suggested Professional Reply
Write a clear, polite, ready-to-send reply.

Email:
{email_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content


def scheduling_analysis(email_text):
    prompt = f"""
You are an AI scheduling assistant.

Analyse the scheduling message below and return the result in this exact structure:

### Email Type
Scheduling / Meeting Coordination.

### People Involved
Identify any people or groups mentioned.

### Proposed Dates / Times
Extract any dates, days, times, or availability mentioned.

### Scheduling Problem
Explain the main coordination issue.

### Suggested Best Next Step
Recommend what should happen next.

### Suggested Reply
Write a polite reply that reduces back-and-forth and moves scheduling forward.

Message:
{email_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content


def general_admin_analysis(email_text):
    prompt = f"""
You are an AI admin workflow assistant.

Analyse the email below and return the result in this exact structure:

### Email Type
State the type of admin request.

### Priority
Low, Medium, or High.

### Summary
Summarise the email clearly.

### Required Actions
List the actions that need to be taken.

### Suggested Reply
Write a professional response.

Email:
{email_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content


def run_analysis(email_text):
    intent = detect_email_intent(email_text)

    if "scheduling" in intent:
        result = scheduling_analysis(email_text)
    elif "customer_support" in intent:
        result = customer_support_analysis(email_text)
    elif "general_admin" in intent:
        result = general_admin_analysis(email_text)
    else:
        result = general_admin_analysis(email_text)

    return intent, result


# -----------------------------
# UI
# -----------------------------
st.title("📬 AI Communication Assistant")

st.markdown("""
### Turn emails into action instantly

- 📧 Handle customer support emails faster  
- 📅 Simplify scheduling conversations  
- ⚙️ Organise admin workflows  

Built to reduce repetitive work and save time.
""")

st.divider()

# -----------------------------
# SAMPLE EMAILS
# -----------------------------
support_example = """Hi, I ordered last week but haven’t received my delivery. 
This is very frustrating as I needed it urgently. 
Can someone please check what happened and update me today?"""

scheduling_example = """Hi, I am trying to arrange a meeting with three people next week. 
Tuesday afternoon works for me, but Sarah can only do Wednesday morning and James has not replied yet. 
Can you help find a time that works?"""

admin_example = """Hi, please can you update the client spreadsheet, confirm the appointment for Friday, 
and send the report to the manager before 3pm today?"""

if "email_text" not in st.session_state:
    st.session_state.email_text = ""

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📧 Support Example"):
        st.session_state.email_text = support_example

with col2:
    if st.button("📅 Scheduling Example"):
        st.session_state.email_text = scheduling_example

with col3:
    if st.button("⚙️ Admin Example"):
        st.session_state.email_text = admin_example

# -----------------------------
# TEXT INPUT
# -----------------------------
email_text = st.text_area(
    "Paste an email or message",
    value=st.session_state.email_text,
    height=240,
    placeholder="Paste a customer support email, scheduling message, or admin task here..."
)

st.session_state.email_text = email_text

# -----------------------------
# ANALYSE BUTTON
# -----------------------------
if st.button("Analyse Message"):
    if not email_text.strip():
        st.warning("Please paste an email or message first.")
    else:
        with st.spinner("Analysing communication workflow..."):
            try:
                intent, result = run_analysis(email_text)

                st.success("Analysis complete ✅")

                st.markdown("### 🧠 Detected Workflow")
                st.info(intent.replace("_", " ").title())

                st.markdown("### 📊 Analysis Result")
                st.markdown(result)

            except Exception as e:
                st.error(f"Something went wrong: {e}")

st.divider()
st.caption("Built by 1stKings — AI systems that turn communication into action.")