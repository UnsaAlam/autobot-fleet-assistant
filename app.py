"""
AutoBot — AI-Powered Vehicle Rental & Workshop Assistant
Main Streamlit Application with Secure User Access (WhatsApp Inspired Design)
"""

import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import pandas as pd

from data_modules.data_loader import load_all_data, get_data_summary
from chat_modules.chatbot import get_system_prompt, get_streaming_response
from ui_modules.dashboard import render_dashboard
from auth import require_login

# ── Load environment ──────────────────────────────────────────────────────────
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")

# Load SMTP variables
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
try:
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
except ValueError:
    SMTP_PORT = 587
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL", "")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AutoBot | WhatsApp Assistant",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session State Initialisation ────────────────────────────────────────────────
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Custom CSS (WhatsApp Web Inspired Premium Theme) ──────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    * { font-family: 'Inter', sans-serif; }

    /* Hide default streamlit branding but preserve header collapse button */
    #MainMenu { display: none !important; }
    footer { display: none !important; }
    [data-testid="stDecoration"] { display: none !important; }
    [data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Sidebar styling to look like WhatsApp left panel */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        font-size: 15px;
        font-weight: 600;
        padding: 8px 4px;
        color: #111B21 !important;
    }
    
    /* Input & general widgets look cleaner and light */
    .stTextInput input {
        background-color: #F0F2F5 !important;
        border: 1px solid #E2E8F0 !important;
        color: #111B21 !important;
        border-radius: 8px !important;
    }
    .stTextInput label {
        color: #54656F !important;
        font-weight: 600 !important;
    }

    /* Chat input styling matching WhatsApp text input bar */
    .stChatInput > div { 
        border-color: #E2E8F0 !important; 
        background-color: #FFFFFF !important;
        border-radius: 20px !important;
    }
    .stChatInput textarea {
        color: #111B21 !important;
    }
    .stChatInput > div:focus-within { 
        border-color: #008069 !important; 
        box-shadow: 0 0 0 1px #008069 !important; 
    }

    /* Chat messages formatted like WhatsApp bubbles */
    [data-testid="stChatMessage"] {
        border-radius: 12px;
        border: none !important;
        margin-bottom: 12px;
        padding: 14px 18px !important;
        box-shadow: 0 1px 2px rgba(11,20,26,.08) !important;
    }
    
    /* WhatsApp Incoming bubble (assistant) */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]),
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatar"] img[alt="assistant"]),
    [data-testid="stChatMessage"][data-testid="stChatMessage-assistant"] {
        background-color: #FFFFFF !important;
        color: #111B21 !important;
        border-bottom-left-radius: 0px !important;
    }

    /* WhatsApp Outgoing bubble (user) */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]),
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatar"] img[alt="user"]),
    [data-testid="stChatMessage"][data-testid="stChatMessage-user"] {
        background-color: #D9FDD3 !important;
        color: #111B21 !important;
        border-bottom-right-radius: 0px !important;
    }

    /* Hero header matching WhatsApp colors and perfectly centered */
    .hero {
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        width: 100% !important;
        padding: 24px 20px 8px !important;
    }
    .hero h1 {
        font-size: 32px !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #008069, #128C7E) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        margin: 0 auto 6px auto !important;
        text-align: center !important;
    }
    .hero p {
        color: #54656F !important;
        font-size: 14px !important;
        max-width: 500px !important;
        margin: 0 auto !important;
        text-align: center !important;
    }

    /* Hide Streamlit header anchor links globally */
    .main .element-container a.anchor,
    .main a.anchor,
    h1 a.anchor, h2 a.anchor, h3 a.anchor, h4 a.anchor, h5 a.anchor, h6 a.anchor,
    h1 a, h2 a, h3 a, h4 a, h5 a, h6 a,
    .a-anchor,
    [data-testid="stHeaderActionElements"],
    .stHeadera,
    a[href^="#"] {
        display: none !important;
    }


    /* Shift page components upwards */
    [data-testid="block-container"] {
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
    }

    /* Buttons styling to WhatsApp classic green */
    .refresh-btn button, .stButton button {
        background: #008069 !important;
        color: white !important;
        border: none !important;
        border-radius: 20px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    .refresh-btn button:hover, .stButton button:hover {
        background: #006653 !important;
        box-shadow: 0 4px 10px rgba(0, 128, 105, 0.25) !important;
        color: white !important;
    }

    /* Login Form styling as modern WhatsApp Web login card */
    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 16px !important;
        padding: 24px 30px !important;
        box-shadow: 0 10px 30px rgba(0,0,0,0.06) !important;
    }
    div[data-testid="stForm"] input {
        background-color: #F0F2F5 !important;
    }
</style>
""", unsafe_allow_html=True)


# ── Login ──
st.session_state.user_name = require_login()

# ── Validation ────────────────────────────────────────────────────────────────
def check_config():
    """Verify that API keys are configured."""
    errors = []
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        errors.append("🔑 **GROQ_API_KEY** is not set in `.env`")
    if not SHEET_ID or SHEET_ID == "your_google_sheet_id_here":
        errors.append("📄 **GOOGLE_SHEET_ID** is not set in `.env`")
    return errors


# ── Load Live Data ───────────────────────────────────────────────────────────
config_errors = check_config()
if config_errors:
    st.markdown("""
    <div class="hero">
        <h1>⚙️ Setup Required</h1>
        <p>Configure your environment variables to get started.</p>
    </div>
    """, unsafe_allow_html=True)
    for err in config_errors:
        st.error(err)
    st.info("""
    **How to set up:**
    1. Open the `.env` file in the project root
    2. Set your `GROQ_API_KEY` (get one free at [console.groq.com](https://console.groq.com))
    3. Set your `GOOGLE_SHEET_ID` from your Google Sheet URL
    4. Make sure your Google Sheet is **published to the web** (File → Share → Publish to web → CSV)
    5. Restart the app
    """)
    st.stop()

# Load all data tabs securely
try:
    data = load_all_data(SHEET_ID)
except Exception as e:
    st.markdown("""
    <div class="hero">
        <h1>🔒 Google Sheet Access Error</h1>
        <p>We could not connect to your Google Sheet. Please follow these steps to make it accessible.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Render error nicely
    st.error(f"**Error Details:** {str(e)}")
    
    st.info("""
    ### 📋 How to make your Google Sheet public:
    
    1. **Open your Google Sheet** in your web browser.
    2. Click the blue **Share** button at the top-right of your screen.
    3. Under **General access**, change **Restricted** to **Anyone with the link**.
    4. Ensure the role is set to **Viewer**.
    5. **Publish to Web (Recommended):**
       - Go to **File ➔ Share ➔ Publish to web**.
       - Choose **Entire Document** and **Comma-separated values (.csv)**.
       - Click **Publish** and copy the link.
    6. Double check that your `GOOGLE_SHEET_ID` in `.env` is correct.
    """)
    
    if st.button("🔄 Retry Connection", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.stop()


# ── PAGE: Authenticated Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 10px;">
        <div style="font-size:48px;">💬</div>
        <h2 style="margin:8px 0 2px; font-size:22px; font-weight:800;
            background:linear-gradient(135deg,#008069,#128C7E);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
            AutoBot
        </h2>
        <p style="color:#54656F; font-size:12px; margin:0;">
            Vehicle Rental & Workshop AI
        </p>
    </div>
    <hr style="border-color:#E2E8F0; margin:16px 0;">
    """, unsafe_allow_html=True)

    # Welcome Banner
    st.markdown(f"""
    <div style="padding: 12px; background: rgba(0,128,105,0.06); border-radius: 10px; border: 1px solid rgba(0,128,105,0.15); margin-bottom: 16px; text-align: center;">
        <p style="margin: 0; font-size: 11px; color: #54656F; text-transform: uppercase; letter-spacing: 0.5px;">Active Session</p>
        <p style="margin: 4px 0 0; font-size: 14px; font-weight: 700; color: #111B21;">👤 {st.session_state.user_name}</p>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["💬  Chat for Queries", "📊  View Dashboard", "📧  Email Summary"],
        label_visibility="collapsed",
    )

    st.markdown("<hr style='border-color:#E2E8F0; margin:16px 0;'>", unsafe_allow_html=True)

    # Sidebar Buttons
    st.markdown('<div class="refresh-btn">', unsafe_allow_html=True)
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)

    if st.button("🚪 Log Out", use_container_width=True):
        st.session_state.pop("login_user", None)
        st.session_state.user_name = ""
        st.session_state.messages = []
        st.rerun()

    st.markdown("""
    <div style="position:fixed; bottom:16px; left:16px; right:16px;
                max-width:240px; text-align:center;">
        <p style="color:#888; font-size:11px; margin:0;">
            Powered by Groq AI & Streamlit<br>
            Melbourne, Australia 🇦🇺
        </p>
    </div>
    """, unsafe_allow_html=True)


# ── PAGE: Chat ────────────────────────────────────────────────────────────────
if "Chat" in page:
    st.markdown("""
    <div class="hero">
        <h1>💬 AutoBot Chat</h1>
        <p>Ask anything about fleet, bookings, payments, or workshop services.</p>
    </div>
    """, unsafe_allow_html=True)

    # Build system prompt with live data
    data_summary = get_data_summary(data)
    system_msg = {"role": "system", "content": get_system_prompt(data_summary)}

    # Display chat history
    for msg in st.session_state.messages:
        avatar = "🧑‍💼" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input("Ask about vehicles, bookings, payments..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑‍💼"):
            st.markdown(prompt)

        # Build message history with the system prompt
        api_messages = [system_msg] + [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ]

        # Stream API response
        client = Groq(api_key=GROQ_API_KEY)
        with st.chat_message("assistant", avatar="🤖"):
            response = st.write_stream(
                get_streaming_response(client, api_messages)
            )

        st.session_state.messages.append(
            {"role": "assistant", "content": response}
        )

        # Log this interaction for operations analysis
        try:
            from chat_modules.interaction_logger import log_chat_interaction
            log_chat_interaction(
                user_name=st.session_state.user_name,
                message=prompt,
                reply=response
            )
        except Exception as e:
            pass

# ── PAGE: Dashboard ───────────────────────────────────────────────────────────
elif "Dashboard" in page:
    st.markdown("""
    <div class="hero">
        <h1>📊 Business Dashboard</h1>
        <p>Real-time KPIs from your Google Sheets data.</p>
    </div>
    """, unsafe_allow_html=True)

    render_dashboard(data)

# ── PAGE: Email Summary Preview ───────────────────────────────────────────────
elif "Email" in page:
    st.markdown("""
    <div class="hero">
        <h1>📧 Agentic AI Operations Summary</h1>
        <p>Autonomously analyzes today's customer interactions and drafts the daily report using Groq Llama 3.</p>
    </div>
    """, unsafe_allow_html=True)

    from report_modules.email_generator import generate_daily_business_summary_html, generate_daily_business_summary_text
    from chat_modules.interaction_logger import get_today_interactions, clear_logs
    from analysis_modules.ai_analyzer import analyze_conversations_with_ai

    fleet_df = data.get("fleet", pd.DataFrame())
    bookings_df = data.get("bookings", pd.DataFrame())

    # --- Fetch Today's Conversations ---
    today_logs = get_today_interactions()

    # Expandable view to inspect today's chats
    st.markdown("### 💬 Today's Customer Conversations")
    with st.expander(f"📁 View Live Conversation Logs ({len(today_logs)} interactions)", expanded=True):
        if not today_logs:
            st.info("No active chat sessions recorded yet today.")
        else:
            for log in today_logs:
                st.markdown(f"""
                <div style="background-color:#F0F2F5; border-radius:10px; padding:12px; margin-bottom:12px; border-left: 4px solid #008069;">
                    <p style="margin:0; font-size:11px; color:#54656F;"><b>🕒 {log.get('timestamp')} | Customer: {log.get('user')}</b></p>
                    <p style="margin:4px 0 2px; font-size:13px; color:#111B21;"><b>💬 Inquiry:</b> {log.get('message')}</p>
                    <p style="margin:0; font-size:13px; color:#008069;"><b>🤖 AutoBot:</b> {log.get('reply')}</p>
                </div>
                """, unsafe_allow_html=True)

    # --- Auto Run AI Analysis on Page Load / Log Change ---
    logs_len = len(today_logs)
    if "last_analyzed_len" not in st.session_state or st.session_state.last_analyzed_len != logs_len or "daily_ai_stats" not in st.session_state:
        st.session_state.daily_ai_stats = analyze_conversations_with_ai(today_logs, GROQ_API_KEY)
        st.session_state.last_analyzed_len = logs_len

    # Clear log and fresh session control
    if st.button("🗑️ Clear Log & Start Fresh Session", use_container_width=True):
        clear_logs()
        st.session_state.messages = []
        if "daily_ai_stats" in st.session_state:
            del st.session_state.daily_ai_stats
        if "last_analyzed_len" in st.session_state:
            del st.session_state.last_analyzed_len
        st.success("🧼 Logs cleared! Refreshing...")
        st.rerun()

    # --- Fetch Live Metrics ---
    fleet_summary = {"total": 0, "rented": 0, "maintenance": 0, "available": 0}
    if not fleet_df.empty and "Status" in fleet_df.columns:
        fleet_summary["total"] = len(fleet_df)
        fleet_summary["rented"] = len(fleet_df[fleet_df["Status"].astype(str).str.strip().str.lower() == "rented"])
        fleet_summary["maintenance"] = len(fleet_df[fleet_df["Status"].astype(str).str.strip().str.lower() == "maintenance"])
        fleet_summary["available"] = len(fleet_df[fleet_df["Status"].astype(str).str.strip().str.lower() == "available"])

    billing_summary = {"total_due": 0.0, "pending_count": 0}
    if not bookings_df.empty:
        if "Balance_Due" in bookings_df.columns:
            billing_summary["total_due"] = float(bookings_df["Balance_Due"].sum())
        if "Payment_Status" in bookings_df.columns:
            billing_summary["pending_count"] = len(bookings_df[bookings_df["Payment_Status"].astype(str).str.strip().str.lower() == "pending"])

    # Get values from AI extracted stats
    stats = st.session_state.daily_ai_stats
    enquiries = stats.get("enquiries", 0)
    bookings_confirmed = stats.get("bookings_confirmed", 0)
    workshop_jobs = stats.get("workshop_jobs", 0)
    extensions = stats.get("extensions", 0)
    accidents = stats.get("accidents", 0)
    escalations = stats.get("escalations", 0)
    concise_sentence = stats.get("summary", "")

    # --- Compile Emails ---
    email_html = generate_daily_business_summary_html(
        enquiries=enquiries,
        bookings_confirmed=bookings_confirmed,
        workshop_jobs=workshop_jobs,
        extensions=extensions,
        accidents=accidents,
        escalations=escalations,
        fleet_summary=fleet_summary,
        billing_summary=billing_summary
    )
    
    email_text = generate_daily_business_summary_text(
        enquiries=enquiries,
        bookings_confirmed=bookings_confirmed,
        workshop_jobs=workshop_jobs,
        extensions=extensions,
        accidents=accidents,
        escalations=escalations,
        fleet_summary=fleet_summary,
        billing_summary=billing_summary
    )

    # --- Renders Preview Tabs ---
    tab1, tab2 = st.tabs(["✨ Visual Preview (HTML)", "📝 Plain Text & Copy"])

    with tab1:
        st.markdown("### HTML Summary Preview")
        st.components.v1.html(email_html, height=580, scrolling=True)

    with tab2:
        st.markdown("### Concise Email Text (Simple Business Language)")
        st.info(f"**AI Extracted Concise Sentence:**\n\n`“{concise_sentence}”`")
        st.code(email_text, language="text")

    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label="📥 Download HTML Report",
            data=email_html,
            file_name="daily_operations_summary.html",
            mime="text/html",
            use_container_width=True,
        )
    with col_dl2:
        st.download_button(
            label="📥 Download Plain Text Report",
            data=email_text,
            file_name="daily_operations_summary.txt",
            mime="text/plain",
            use_container_width=True,
        )

    # --- SMTP Dispatch Section ---
    st.markdown("<hr style='border-color:#E2E8F0; margin:25px 0;'>", unsafe_allow_html=True)
    st.markdown("### ✉️ Dispatch Operations Report")
    
    if not SENDER_PASSWORD or SENDER_PASSWORD == "your_gmail_app_password_here":
        st.warning("⚠️ **Gmail SMTP Dispatch is locked.** Please set your secure Gmail App Password in your `.env` file first.")
        st.info("""
        **How to get your Gmail App Password:**
        1. Open your browser and go to your **Google Account settings**: [myaccount.google.com](https://myaccount.google.com)
        2. Navigate to the **Security** tab in the left-hand menu.
        3. Make sure **2-Step Verification** is enabled under the *How you sign in to Google* section.
        4. Search for **App passwords** or go directly to: [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
        5. Generate a new app password (give it a descriptive name like "AutoBot").
        6. Copy the generated **16-character code** (it looks like `abcd efgh ijkl mnop`).
        7. Paste it (without spaces) into the `SENDER_PASSWORD` field inside your project's `.env` file:
           `SENDER_PASSWORD=abcdefghijklmnop`
        8. Save the `.env` file and retry sending!
        """)
    else:
        st.info(f"📧 Ready to dispatch report from **{SENDER_EMAIL}** to **{RECEIVER_EMAIL}**.")
        if st.button("📧 Send Operations Summary to the configured recipient", use_container_width=True):
            with st.spinner("Dispatching secure SMTP summary..."):
                try:
                    from report_modules.email_generator import send_daily_summary_email
                    send_daily_summary_email(
                        sender_email=SENDER_EMAIL,
                        sender_password=SENDER_PASSWORD,
                        receiver_email=RECEIVER_EMAIL,
                        smtp_server=SMTP_SERVER,
                        smtp_port=SMTP_PORT,
                        html_content=email_html,
                        text_content=email_text
                    )
                    st.success(f"✅ Daily Operations Summary successfully dispatched to **{RECEIVER_EMAIL}**!")
                except Exception as e:
                    st.error(f"❌ Failed to dispatch email: {str(e)}")




