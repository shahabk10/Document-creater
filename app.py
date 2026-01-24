import streamlit as st
import google.generativeai as genai
from supabase import create_client, Client
from fpdf import FPDF
from docx import Document
import time
import requests
from streamlit_lottie import st_lottie
from io import BytesIO

# ==========================================
# 1. PAGE CONFIG & ASSETS
# ==========================================
st.set_page_config(page_title="QuickAssign Ultimate", page_icon="🎓", layout="wide")

def load_lottieurl(url):
    try:
        r = requests.get(url)
        return r.json() if r.status_code == 200 else None
    except: return None

# Animations
anim_robot = load_lottieurl("https://lottie.host/020050b1-5618-406c-824a-0e998774775d/zR72s0H6rM.json")
anim_brain = load_lottieurl("https://lottie.host/93386617-5755-4428-9844-3250284e3650/S9k4XN7a2v.json")
anim_write = load_lottieurl("https://lottie.host/6e088720-6d87-4d8e-a226-f7f3299292d5/yI0Oml4Jk9.json")

# ==========================================
# 2. FUTURISTIC CSS (Glassmorphism)
# ==========================================
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        color: white;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 25px;
        margin-bottom: 20px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(255,255,255,0.1);
        border-radius: 10px;
        color: white;
        padding: 10px 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FE6B8B !important;
        color: white !important;
    }
    h1, h2, h3 { color: white !important; }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 3. BACKEND SETUP
# ==========================================
SUPABASE_URL = "https://qbvbuchkdjflejsyvzzr.supabase.co"
SUPABASE_KEY = "sb_publishable_Kor1GcIZtK4bi4CyO4z0jg_z3m5aNMS"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    API_KEY = st.secrets["GOOGLE_API_KEY"]
except:
    API_KEY = "YAHAN_APNI_AIZA_KEY_DALO" # Local ke liye

genai.configure(api_key=API_KEY)

# ==========================================
# 4. FUNCTIONS
# ==========================================
def init_user_credits(email):
    try:
        data = supabase.table("user_credits").select("*").eq("email", email).execute()
        if len(data.data) == 0:
            supabase.table("user_credits").insert({"email": email, "credits": 5}).execute() # New user gets 5
            return 5
        return data.data[0]['credits']
    except: return 0

def deduct_credit(email):
    current = init_user_credits(email)
    if current > 0:
        new_credit = current - 1
        supabase.table("user_credits").update({"credits": new_credit}).eq("email", email).execute()
        return True
    return False

def generate_ai_content(prompt):
    model = genai.GenerativeModel('gemini-flash-latest')
    return model.generate_content(prompt).text

def create_doc(text):
    doc = Document()
    clean_text = text.replace('*', '')
    for p in clean_text.split('\n'):
        if p.strip(): doc.add_paragraph(p)
    bio = BytesIO()
    doc.save(bio)
    return bio.getvalue()

# ==========================================
# 5. AUTH SYSTEM
# ==========================================
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    c1, c2 = st.columns([1,1])
    with c1: st_lottie(anim_robot, height=350)
    with c2:
        st.markdown("<br><div class='glass-card'><h2>🚀 Student Portal</h2>", unsafe_allow_html=True)
        choice = st.selectbox("Action", ["Login", "Sign Up"])
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.button("Enter Dashboard"):
            if choice == "Sign Up":
                try:
                    auth = supabase.auth.sign_up({"email": email, "password": password})
                    if auth.user: 
                        st.success("Created! Please Login.")
                        init_user_credits(email)
                except Exception as e: st.error(str(e))
            else:
                try:
                    auth = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    if auth.user:
                        st.session_state['logged_in'] = True
                        st.session_state['user_email'] = email
                        st.rerun()
                except: st.error("Wrong email or password")
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ==========================================
# 6. MAIN APP (WITH TABS)
# ==========================================
user = st.session_state['user_email']
credits = init_user_credits(user)

with st.sidebar:
    st_lottie(anim_brain, height=100)
    st.markdown(f"### 👤 {user}")
    st.markdown(f"**Credits:** `{credits}`")
    st.progress(credits/10)
    if st.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()

st.title("🎓 QuickAssign Ultimate")

if credits <= 0:
    st.error("⚠️ No credits left! Please upgrade.")
    st.stop()

# TABS FOR FEATURES
tab1, tab2, tab3 = st.tabs(["📝 Assignment Writer", "🤖 AI Humanizer", "❓ Quiz Generator"])

# --- TAB 1: ASSIGNMENT WRITER ---
with tab1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1: topic = st.text_input("Essay Topic", placeholder="e.g. Climate Change")
    with col2: tone = st.selectbox("Tone", ["Academic", "Simple English", "Persuasive"])
    
    if st.button("Generate Essay (1 Credit)", key="btn_essay"):
        if deduct_credit(user):
            with st.spinner("Writing..."):
                prompt = f"Write a {tone} essay on '{topic}'. Include References at the end. No emojis."
                res = generate_ai_content(prompt)
                st.session_state['essay_res'] = res
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    
    if 'essay_res' in st.session_state:
        st.text_area("Result", st.session_state['essay_res'], height=300)
        st.download_button("💾 Download Word", create_doc(st.session_state['essay_res']), "essay.docx")

# --- TAB 2: AI HUMANIZER (PARAPHRASER) ---
with tab2:
    st.info("💡 Paste robotic AI text here, and we'll rewrite it to sound human.")
    raw_text = st.text_area("Paste Text Here")
    
    if st.button("Humanize Text (1 Credit)", key="btn_human"):
        if raw_text and deduct_credit(user):
            with st.spinner("Humanizing..."):
                # Prompt Engineering for Human-like text
                prompt = f"Rewrite the following text to sound natural, like a human student wrote it. Vary sentence structure and avoid jargon:\n\n{raw_text}"
                res = generate_ai_content(prompt)
                st.session_state['human_res'] = res
                st.rerun()
    
    if 'human_res' in st.session_state:
        st.success("✅ Humanized Output:")
        st.write(st.session_state['human_res'])
        st.button("Copy Output") # Streamlit mein copy button native nahi hota, user select karke copy karega

# --- TAB 3: EXAM QUIZ GENERATOR (UPDATED) ---
with tab3:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("❓ Exam Preparation Hub")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        quiz_topic = st.text_input("Enter Subject/Topic", placeholder="e.g. Biology - Photosynthesis")
    with col2:
        # Slider: 5 se lekar 50 tak select karne ki azadi
        num_questions = st.slider("Number of MCQs", min_value=5, max_value=50, value=20, step=5)
    
    if st.button("🚀 Generate Quiz (1 Credit)", key="btn_quiz"):
        if not quiz_topic:
            st.error("Please enter a topic first.")
        elif deduct_credit(user):
            with st.spinner(f"Generating {num_questions} MCQs... (Thoda time lagega)"):
                # Updated Prompt for 50 MCQs
                prompt = (
                    f"Create a comprehensive exam quiz with exactly {num_questions} Multiple Choice Questions (MCQs) on '{quiz_topic}'. "
                    "Format each question clearly with 4 options (A, B, C, D). "
                    "At the very end of the output, provide a separate 'Answer Key' list. "
                    "Do not provide answers immediately after the question."
                )
                
                try:
                    res = generate_ai_content(prompt)
                    st.session_state['quiz_res'] = res
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.error("Not enough credits!")

    st.markdown("</div>", unsafe_allow_html=True)

    # Result Display
    if 'quiz_res' in st.session_state:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("### 📝 Your Practice Quiz")
        st.write(st.session_state['quiz_res'])
        
        # Download Quiz as Text File
        st.download_button(
            label="📥 Download Quiz (Text)",
            data=st.session_state['quiz_res'],
            file_name=f"Quiz_{num_questions}_MCQs.txt",
            mime="text/plain"
        )
        st.markdown("</div>", unsafe_allow_html=True)
