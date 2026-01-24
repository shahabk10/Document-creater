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
# 1. PAGE CONFIG
# ==========================================
st.set_page_config(page_title="QuickAssign Ultimate", page_icon="🎓", layout="wide")

def load_lottieurl(url):
    try:
        r = requests.get(url)
        if r.status_code != 200: return None
        return r.json()
    except: return None

# Animations
anim_robot = load_lottieurl("https://lottie.host/020050b1-5618-406c-824a-0e998774775d/zR72s0H6rM.json")
anim_brain = load_lottieurl("https://lottie.host/93386617-5755-4428-9844-3250284e3650/S9k4XN7a2v.json")

# ==========================================
# 2. SUPER CSS (FIXING TABS & INPUTS) 🛠️
# ==========================================
st.markdown("""
    <style>
    /* 1. Main Background */
    .stApp {
        background: linear-gradient(135deg, #0a192f 0%, #172a45 50%, #0a192f 100%);
        color: white;
    }

    /* 2. Sidebar Full Fix */
    section[data-testid="stSidebar"] {
        background-color: #0a192f !important;
        border-right: 1px solid rgba(255,255,255,0.1);
    }
    section[data-testid="stSidebar"] * {
        color: white !important; /* Sidebar text white */
    }

    /* 3. INPUT FIELDS & LABELS (Jahan Topic/Tone likha hai) */
    .stTextInput > label, .stSelectbox > label, .stTextArea > label, .stSlider > label {
        color: #ffffff !important; /* Labels White */
        font-weight: bold;
    }
    /* Input Dabba (Box) */
    .stTextInput > div > div > input {
        color: white !important;
        background-color: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    /* Select Dropdown Box */
    .stSelectbox > div > div > div {
        color: white !important;
        background-color: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }

    /* 4. TABS FIX (Jo Writer/Quiz nazar nahi aa raha tha) */
    button[data-baseweb="tab"] {
        color: rgba(255, 255, 255, 0.6) !important; /* Unselected Tab */
        font-weight: bold;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffffff !important; /* Selected Tab */
        background-color: rgba(255, 255, 255, 0.1) !important;
        border-top: 2px solid #4facfe !important;
    }

    /* 5. LOGOUT BUTTON FIX */
    div.stButton > button {
        background: linear-gradient(45deg, #00d2ff, #3a7bd5);
        color: white !important;
        border: none;
        font-weight: bold;
    }
    /* Logout button specific (Sidebar mein) */
    section[data-testid="stSidebar"] div.stButton > button {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white !important;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        background: #ff4b4b !important; /* Red on hover */
        border: none;
    }

    /* 6. GLASS CARD & PRICING */
    .glass-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 35px;
        margin-bottom: 25px;
    }
    .pricing-box {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 15px;
        margin-top: 10px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .price-row {
        display: flex; justify-content: space-between;
        margin-bottom: 8px; font-size: 14px;
        color: #ddd !important;
        border-bottom: 1px dashed rgba(255,255,255,0.1);
        padding-bottom: 4px;
    }
    .price-tag { color: #4facfe !important; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 3. BACKEND
# ==========================================
SUPABASE_URL = "https://qbvbuchkdjflejsyvzzr.supabase.co"
SUPABASE_KEY = "sb_publishable_Kor1GcIZtK4bi4CyO4z0jg_z3m5aNMS"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

try: API_KEY = st.secrets["GOOGLE_API_KEY"]
except: API_KEY = "YAHAN_KEY_DALO" 
genai.configure(api_key=API_KEY)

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
# 4. AUTH SCREEN
# ==========================================
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown("<br><br><div class='glass-card'>", unsafe_allow_html=True)
        col_anim, col_title = st.columns([1, 3])
        with col_anim: st.markdown("<h1>🚀</h1>", unsafe_allow_html=True)
        with col_title: st.markdown("<h1 style='margin-top: 20px; color: white;'>Student Portal</h1>", unsafe_allow_html=True)
        st.markdown("---")
        
        choice = st.selectbox("Select Action", ["Login", "Sign Up"])
        email = st.text_input("Email", placeholder="student@email.com")
        password = st.text_input("Password", type="password")
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚀 Proceed", use_container_width=True):
            if choice == "Sign Up":
                try:
                    auth = supabase.auth.sign_up({
                        "email": email, "password": password,
                        "options": {"data": {"full_name": email.split("@")[0]}, 
                        "email_redirect_to": "https://quickassign-pro.streamlit.app/"}
                    })
                    if auth.user and not auth.session: st.success("✅ Email Sent!")
                    elif auth.user and auth.session:
                        st.success("Created! Login now.")
                        init_user_credits(email)     
                except Exception as e: st.error(str(e))
            elif choice == "Login":
                try:
                    auth = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    if auth.user:
                        st.session_state['logged_in'] = True
                        st.session_state['user_email'] = email
                        st.rerun()    
                except: st.error("❌ Login Failed!")
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ==========================================
# 5. SIDEBAR & DASHBOARD
# ==========================================
user = st.session_state['user_email']
credits = init_user_credits(user)

with st.sidebar:
    if anim_brain: st_lottie(anim_brain, height=120, key="brain_anim")
    
    st.markdown("### 👤 Dashboard")
    st.caption(f"User: {user}")
    
    st.markdown(f"**⚡ Credits: `{credits}`**")
    st.progress(min(credits/10, 1.0))
    st.markdown("---")
    
    # Pricing
    st.markdown("### 💎 Top-up Credits")
    my_whatsapp = "923119381116"
    payment_msg = f"Hello! Buy credits for: {user}"
    whatsapp_url = f"https://wa.me/{my_whatsapp}?text={payment_msg.replace(' ', '%20')}"

    st.markdown(f"""
    <div class="pricing-box">
        <div class="price-row"><span>🥉 Starter (5 Cr)</span> <span class="price-tag">Rs. 150</span></div>
        <div class="price-row"><span>🥈 Standard (20 Cr)</span> <span class="price-tag">Rs. 250</span></div>
        <div class="price-row"><span>🥇 Gold (30 Cr)</span> <span class="price-tag">Rs. 300</span></div>
        <div class="price-row"><span>💠 Platinum (40 Cr)</span> <span class="price-tag">Rs. 400</span></div>
        <div class="price-row" style="color: #ffd700;"><span>👑 Ultimate (50 Cr)</span> <span class="price-tag">Rs. 500</span></div>
    </div>
    <br>
    <a href="{whatsapp_url}" target="_blank" style="text-decoration: none;">
        <button style="width: 100%; background: #25D366; color: white; border: none; padding: 10px; border-radius: 8px; font-weight: bold;">
            Buy via WhatsApp 💬
        </button>
    </a>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state['logged_in'] = False
        st.rerun()

# --- MAIN TABS ---
st.title("🎓 QuickAssign Ultimate")
if credits <= 0: st.error("⚠️ No Credits!"); st.stop()

tab1, tab2, tab3 = st.tabs(["📝 Writer", "🤖 Humanizer", "❓ Quiz"])

with tab1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    # Labels ab White honge CSS ki wajah se
    with c1: topic = st.text_input("Essay Topic", placeholder="e.g. AI Future")
    with c2: tone = st.selectbox("Tone", ["Academic", "Simple"])
    
    if st.button("Generate Essay (1 Cr)", key="btn_essay", use_container_width=True):
        if deduct_credit(user):
            with st.spinner("Writing..."):
                st.session_state['res_essay'] = generate_ai_content(f"Write a {tone} essay on {topic}")
                st.rerun()
    if 'res_essay' in st.session_state:
        st.write(st.session_state['res_essay'])
        st.download_button("Download", create_doc(st.session_state['res_essay']), "essay.docx")
    st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    raw = st.text_area("Paste Text")
    if st.button("Humanize (1 Cr)", key="btn_hum", use_container_width=True):
        if raw and deduct_credit(user):
            with st.spinner("Rewriting..."):
                st.session_state['res_hum'] = generate_ai_content(f"Rewrite naturally:\n{raw}")
                st.rerun()
    if 'res_hum' in st.session_state: st.write(st.session_state['res_hum'])
    st.markdown("</div>", unsafe_allow_html=True)

with tab3:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    c1, c2 = st.columns([2,1])
    with c1: q_top = st.text_input("Quiz Topic")
    with c2: num = st.slider("MCQs", 5, 50, 20)
    if st.button("Generate Quiz (1 Cr)", key="btn_quiz", use_container_width=True):
        if q_top and deduct_credit(user):
            with st.spinner("Creating..."):
                st.session_state['res_quiz'] = generate_ai_content(f"Create {num} MCQs on {q_top} with Answer Key.")
                st.rerun()
    if 'res_quiz' in st.session_state:
        st.write(st.session_state['res_quiz'])
        st.download_button("Download", st.session_state['res_quiz'], "quiz.txt")
    st.markdown("</div>", unsafe_allow_html=True)
