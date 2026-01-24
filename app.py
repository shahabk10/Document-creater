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
        if r.status_code != 200:
            return None
        return r.json()
    except:
        return None

# Animations Load Karna (Ab agar fail hua to app crash nahi hogi)
anim_robot = load_lottieurl("https://lottie.host/020050b1-5618-406c-824a-0e998774775d/zR72s0H6rM.json")
anim_brain = load_lottieurl("https://lottie.host/93386617-5755-4428-9844-3250284e3650/S9k4XN7a2v.json")
anim_write = load_lottieurl("https://lottie.host/6e088720-6d87-4d8e-a226-f7f3299292d5/yI0Oml4Jk9.json")

# ==========================================
# 2. CSS STYLING
# ==========================================
st.markdown("""
  <style>
/* 1. Background: Deep Space Purple Gradient */
.stApp {
    background: linear-gradient(135deg, #141E30 0%, #243B55 100%);
    color: white;
}

/* 2. Glass Card: Thoda blue tint ke sath */
.glass-card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(15px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    border-radius: 15px;
    padding: 20px;
}

/* 3. Button: Neon Pink to Orange Gradient */
.stButton>button {
    background: linear-gradient(45deg, #FF416C, #FF4B2B);
    color: white;
    border: none;
    border-radius: 10px;
    box-shadow: 0 4px 15px rgba(255, 65, 108, 0.4);
}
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
    API_KEY = "YAHAN_APNI_KEY_DALO" # Local testing

genai.configure(api_key=API_KEY)

# ==========================================
# 4. FUNCTIONS
# ==========================================
def init_user_credits(email):
    try:
        data = supabase.table("user_credits").select("*").eq("email", email).execute()
        if len(data.data) == 0:
            supabase.table("user_credits").insert({"email": email, "credits": 5}).execute()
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
# 5. AUTH SYSTEM (FIXED ERROR HERE)
# ==========================================
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    c1, c2 = st.columns([1,1])
    
    # --- YAHAN FIX KIYA HAI ---
    with c1: 
        if anim_robot:
            st_lottie(anim_robot, height=350, key="login_anim")
        else:
            st.markdown("## 🤖") # Fallback agar animation na chale
            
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
# 6. MAIN APP
# ==========================================
user = st.session_state['user_email']
credits = init_user_credits(user)

with st.sidebar:
    if anim_brain:
        st_lottie(anim_brain, height=100, key="brain_anim")
    st.markdown(f"### 👤 {user}")
    st.markdown(f"**Credits:** `{credits}`")
    st.progress(min(credits/10, 1.0))
    if st.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()

st.title("🎓 QuickAssign Ultimate")

if credits <= 0:
    st.error("⚠️ No credits left! Please upgrade.")
    st.stop()

tab1, tab2, tab3 = st.tabs(["📝 Assignment Writer", "🤖 AI Humanizer", "❓ Quiz Generator"])

# --- TAB 1 ---
with tab1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1: topic = st.text_input("Essay Topic", placeholder="e.g. AI in Healthcare")
    with col2: tone = st.selectbox("Tone", ["Academic", "Simple", "Persuasive"])
    
    if st.button("Generate Essay (1 Credit)", key="btn_essay"):
        if deduct_credit(user):
            with st.spinner("Writing..."):
                prompt = f"Write a {tone} essay on '{topic}'. Include References. No emojis."
                res = generate_ai_content(prompt)
                st.session_state['essay_res'] = res
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    if 'essay_res' in st.session_state:
        st.text_area("Result", st.session_state['essay_res'], height=300)
        st.download_button("💾 Download Word", create_doc(st.session_state['essay_res']), "essay.docx")

# --- TAB 2 ---
with tab2:
    st.info("Paste AI text, we make it human.")
    raw = st.text_area("Paste Text")
    if st.button("Humanize (1 Credit)", key="btn_human"):
        if raw and deduct_credit(user):
            with st.spinner("Humanizing..."):
                res = generate_ai_content(f"Rewrite naturally:\n{raw}")
                st.session_state['human_res'] = res
                st.rerun()
    if 'human_res' in st.session_state:
        st.write(st.session_state['human_res'])

# --- TAB 3 (UPDATED) ---
with tab3:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    c1, c2 = st.columns([2,1])
    with c1: q_topic = st.text_input("Quiz Topic")
    with c2: num = st.slider("Questions", 5, 50, 10)
    
    if st.button("Generate Quiz (1 Credit)", key="btn_quiz"):
        if q_topic and deduct_credit(user):
            with st.spinner("Creating..."):
                prompt = f"Create {num} MCQs on '{q_topic}' with Answer Key at the end."
                res = generate_ai_content(prompt)
                st.session_state['quiz_res'] = res
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    if 'quiz_res' in st.session_state:
        st.write(st.session_state['quiz_res'])
        st.download_button("Download Quiz", st.session_state['quiz_res'], "quiz.txt")


