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
        if r.status_code != 200: return None
        return r.json()
    except: return None

# High-Quality Animations Load Karna
anim_robot = load_lottieurl("https://lottie.host/020050b1-5618-406c-824a-0e998774775d/zR72s0H6rM.json")
anim_brain = load_lottieurl("https://lottie.host/93386617-5755-4428-9844-3250284e3650/S9k4XN7a2v.json")
anim_write = load_lottieurl("https://lottie.host/6e088720-6d87-4d8e-a226-f7f3299292d5/yI0Oml4Jk9.json")

# ==========================================
# 2. ULTRA-MODERN CSS STYLING (THE MAGIC!)
# ==========================================
st.markdown("""
    <style>
    /* 1. MAIN BACKGROUND: Deep Cyber Blue Gradient */
    .stApp {
        background: linear-gradient(135deg, #0a192f 0%, #172a45 50%, #0a192f 100%);
        color: white;
    }
    
    /* 2. TEXT COLOR FIX: Force everything to White */
    h1, h2, h3, p, label, .stSelectbox label, .stTextInput label, .stSlider label {
        color: #ffffff !important;
        font-family: 'sans-serif';
    }

    /* 3. PRO GLASS CARD: Asli Sheeshalook */
    .glass-card {
        background: rgba(255, 255, 255, 0.08); /* Thoda sa safed tint */
        backdrop-filter: blur(20px); /* Zayada dhundla */
        -webkit-backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2); /* Chamakdar border */
        padding: 35px;
        margin-bottom: 25px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3); /* Gehra saaya */
    }

    /* 4. INPUT FIELDS STYLING: Dark & Modern */
    .stTextInput > div > div > input, .stSelectbox > div > div > div {
        background-color: rgba(0, 0, 0, 0.3) !important; /* Dark transparent background */
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        border-radius: 10px;
    }
    /* Input par click karne par glow kare */
    .stTextInput > div > div > input:focus {
        border-color: #4facfe !important;
        box-shadow: 0 0 10px rgba(79, 172, 254, 0.5);
    }

    /* 5. BUTTONS: Cyber Blue Gradient with Glow */
    .stButton > button {
        background: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
        color: white;
        font-weight: bold;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        box-shadow: 0 5px 15px rgba(79, 172, 254, 0.4); /* Glowing shadow */
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(79, 172, 254, 0.6);
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(255,255,255,0.05);
        border-radius: 10px; color: white; border: 1px solid rgba(255,255,255,0.1);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(to right, #4facfe, #00f2fe) !important;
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
# 5. AUTH SYSTEM (LOGIN PAGE)
# ==========================================
# ==========================================
# 5. AUTH SYSTEM (SECURE EMAIL VERIFICATION)
# ==========================================
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        
        # Logo/Animation Area
        col_anim, col_title = st.columns([1, 3])
        with col_anim:
             st.markdown("<h1 style='text-align: center;'>🚀</h1>", unsafe_allow_html=True)
        with col_title:
             st.markdown("<h1 style='margin-top: 20px;'>Student Portal</h1>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        choice = st.selectbox("Select Action", ["Login", "Sign Up"])
        email = st.text_input("Email Address", placeholder="real-email@gmail.com")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("🚀 Proceed", use_container_width=True):
            if choice == "Sign Up":
                try:
                    # Supabase ab Verification Email bhejega
                    auth = supabase.auth.sign_up({
                        "email": email, 
                        "password": password,
                        "options": {
                            "data": {"full_name": email.split("@")[0]},
                            "email_redirect_to": "https://assignment-ai-saas-zi7lxdczoqjgbnbhdqcgjy.streamlit.app/" # Apna Link lagana
                        }
                    })
                    
                    # Agar user object mila, lekin session nahi (matlab unverified)
                    if auth.user and not auth.session:
                        st.success("✅ Confirmation Email Sent! Please check your inbox and click the link to activate your account.")
                        st.info("Tip: Check Spam folder if not found.")
                        # Hum yahan Credits initialize nahi karenge, Login par karenge
                    
                    # Agar session mil gaya (matlab verification OFF hai)
                    elif auth.user and auth.session:
                        st.success("Account Created! You can Login now.")
                        init_user_credits(email)
                        
                except Exception as e:
                    st.error(f"Error: {e}")
            
            elif choice == "Login":
                try:
                    auth = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    
                    if auth.user:
                        # Login Successful
                        st.session_state['logged_in'] = True
                        st.session_state['user_email'] = email
                        
                        # Credits yahan check/create karo
                        init_user_credits(email)
                        st.rerun()
                        
                except Exception as e:
                    st.error("❌ Login Failed! Either email is not verified or password is wrong.")
        
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()
# ==========================================
# 6. MAIN DASHBOARD
# ==========================================
user = st.session_state['user_email']
credits = init_user_credits(user)

# --- SIDEBAR WITH PAYMENT ---
# --- SIDEBAR START ---
with st.sidebar:
    # 1. Animation & User Info
    if anim_brain: st_lottie(anim_brain, height=120, key="brain_anim")
    
    st.markdown(f"### 👤 Dashboard")
    st.caption(f"User: {user}")
    
    # Credits Display
    st.markdown(f"**⚡ Credits Left: `{credits}`**")
    st.progress(min(credits/10, 1.0))
    
    st.markdown("---")
    
    # 2. BEAUTIFUL PRICING SECTION
    st.markdown("### 💎 Top-up Credits")
    
    # WhatsApp Link Logic
    my_whatsapp = "923119381116" # Apna number yahan dalein
    payment_msg = f"Hello! I want to buy credits for my account: {user}"
    whatsapp_url = f"https://wa.me/{my_whatsapp}?text={payment_msg.replace(' ', '%20')}"

    # HTML Pricing Card
   st.markdown("""
    <style>
    /* 1. MAIN APP BACKGROUND */
    .stApp {
        background: linear-gradient(135deg, #0a192f 0%, #172a45 50%, #0a192f 100%);
        color: white;
    }
    
    /* 2. SIDEBAR KO DARK KARNE WALA JAADU 🖤 */
    [data-testid="stSidebar"] {
        background-color: #0a192f !important; /* Dark Blue Background */
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Sidebar ke andar har cheez ko White karo */
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    /* 3. GLASS CARD STYLING */
    .glass-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 35px;
        margin-bottom: 25px;
    }

    /* 4. PRICING CARD STYLING */
    .pricing-box {
        background: rgba(0, 0, 0, 0.3); /* Dark box */
        border-radius: 10px;
        padding: 15px;
        margin-top: 10px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .price-row {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;
        font-size: 14px;
        color: #e0e0e0 !important; /* Light Grey Text */
        border-bottom: 1px dashed rgba(255,255,255,0.1);
        padding-bottom: 4px;
    }
    .price-tag { 
        color: #4facfe !important; /* Blue Price */
        font-weight: bold; 
    }
    
    /* Input Fields ko bhi Dark karo taake sidebar mein ache lagen */
    .stTextInput > div > div > input, .stSelectbox > div > div > div {
        background-color: rgba(255, 255, 255, 0.1) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state['logged_in'] = False
        st.rerun()
# Modern Tabs
tab1, tab2, tab3 = st.tabs(["📝 Assignment Writer", "🤖 AI Humanizer", "❓ Quiz Generator"])

# --- TAB 1: Assignment ---
with tab1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1: topic = st.text_input("📚 Essay Topic", placeholder="e.g. The Future of AI")
    with col2: tone = st.selectbox("🗣️ Tone", ["Academic", "Simple English", "Professional", "Persuasive"])
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("✨ Generate Essay (1 Credit)", key="btn_essay", use_container_width=True):
        if deduct_credit(user):
            with st.spinner("🤖 AI is writing your essay..."):
                prompt = f"Write a {tone} essay on '{topic}'. Include an Introduction, Body Paragraphs with headings, a Conclusion, and a References section. Do not use emojis."
                res = generate_ai_content(prompt)
                st.session_state['essay_res'] = res
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    
    if 'essay_res' in st.session_state:
        st.markdown("<div class='glass-card'><h3>📄 Final Draft</h3>", unsafe_allow_html=True)
        st.write(st.session_state['essay_res'])
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button("💾 Download MS Word (.docx)", create_doc(st.session_state['essay_res']), "essay.docx", type="primary")

# --- TAB 2: Humanizer ---
with tab2:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.info("💡 Paste robotic/ChatGPT text here, and we'll rewrite it to sound natural and human-like.")
    raw = st.text_area("Paste Text Here", height=200)
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🧬 Humanize Text (1 Credit)", key="btn_human", use_container_width=True):
        if raw and deduct_credit(user):
            with st.spinner("🧠 Rewriting naturally..."):
                res = generate_ai_content(f"Rewrite the following text to sound natural, like a human student wrote it. Vary sentence structure, add natural flow, and avoid robotic jargon:\n\n{raw}")
                st.session_state['human_res'] = res
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    
    if 'human_res' in st.session_state:
         st.markdown("<div class='glass-card'><h3>✅ Humanized Output</h3>", unsafe_allow_html=True)
         st.write(st.session_state['human_res'])
         st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 3: Quiz ---
with tab3:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("❓ Exam Prep Quiz")
    c1, c2 = st.columns([2,1])
    with c1: q_topic = st.text_input("📖 Subject/Topic", placeholder="e.g. Biology - Cell Structure")
    with c2: num = st.slider("🔢 Number of MCQs", 5, 50, 20)
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 Generate Quiz (1 Credit)", key="btn_quiz", use_container_width=True):
        if q_topic and deduct_credit(user):
            with st.spinner(f"Generating {num} MCQs..."):
                prompt = f"Create exactly {num} Multiple Choice Questions (MCQs) on '{q_topic}'. Format clearly with 4 options (A,B,C,D). Provide the Answer Key at the very end."
                res = generate_ai_content(prompt)
                st.session_state['quiz_res'] = res
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    
    if 'quiz_res' in st.session_state:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.write(st.session_state['quiz_res'])
        st.download_button("📥 Download Quiz (.txt)", st.session_state['quiz_res'], "quiz.txt", type="primary")
        st.markdown("</div>", unsafe_allow_html=True)








