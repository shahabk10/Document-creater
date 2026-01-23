import streamlit as st
import google.generativeai as genai
from supabase import create_client, Client
from fpdf import FPDF
import time

# ==========================================
# 1. SETUP & CONFIGURATION
# ==========================================
st.set_page_config(page_title="QuickAssign SaaS", page_icon="🎓", layout="wide")

# Custom CSS (App ko sunder banane ke liye)
st.markdown("""
    <style>
    .stApp { background-color: #f8f9fa; }
    h1 { color: #1e3a8a; text-align: center; }
    .stButton>button {
        width: 100%; background-color: #2563eb; color: white;
        border-radius: 10px; padding: 10px; border: none;
    }
    .stButton>button:hover { background-color: #1d4ed8; }
    .result-card { background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    </style>
    """, unsafe_allow_html=True)

# --- CREDENTIALS ---
# Tumhari provide ki gayi keys
SUPABASE_URL = "https://qbvbuchkdjflejsyvzzr.supabase.co"
SUPABASE_KEY = "sb_publishable_Kor1GcIZtK4bi4CyO4z0jg_z3m5aNMS"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Google API Key Setup
try:
    API_KEY = st.secrets["GOOGLE_API_KEY"]
except:
    # Local run ke liye yahan apni Google Key daal dena agar secrets na hon
    API_KEY = "YAHAN_GOOGLE_API_KEY_DAALO"

genai.configure(api_key=API_KEY)

# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def init_user_credits(email):
    """Naye user ko 3 credits do, purane ke check karo"""
    try:
        data = supabase.table("user_credits").select("*").eq("email", email).execute()
        if len(data.data) == 0:
            supabase.table("user_credits").insert({"email": email, "credits": 3}).execute()
            return 3
        else:
            return data.data[0]['credits']
    except Exception as e:
        return 0 # Fallback

def deduct_credit(email):
    """1 Credit kaato"""
    current = init_user_credits(email)
    if current > 0:
        new_credit = current - 1
        supabase.table("user_credits").update({"credits": new_credit}).eq("email", email).execute()
        return True
    return False

def create_pdf(text, topic):
    """PDF Generate karo without crashing"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", size=11)
    
    # Title
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, f"Assignment: {topic}", ln=True, align='C')
    pdf.ln(10)
    
    # Body (Fixing Unicode Errors)
    pdf.set_font("Arial", size=11)
    clean_text = text.encode('latin-1', 'ignore').decode('latin-1')
    pdf.multi_cell(0, 7, clean_text)
    
    return pdf.output(dest='S').encode('latin-1')

# ==========================================
# 3. AUTHENTICATION (Login Screen)
# ==========================================

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.title("🔒 Login Required")
        st.markdown("---")
        
        choice = st.selectbox("Select Action", ["Login", "Sign Up"])
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        
        if st.button("Proceed"):
            if choice == "Sign Up":
                try:
                    auth_resp = supabase.auth.sign_up({"email": email, "password": password})
                    if auth_resp.user:
                        st.success("✅ Account Created! Please Login now.")
                        init_user_credits(email)
                except Exception as e:
                    st.error(f"Sign Up Error: {e}")
            
            elif choice == "Login":
                try:
                    auth_resp = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    if auth_resp.user:
                        st.session_state['logged_in'] = True
                        st.session_state['user_email'] = email
                        st.rerun()
                except Exception as e:
                    st.error("❌ Login Failed! Check email or password.")
    
    st.stop()

# ==========================================
# 4. MAIN DASHBOARD (SaaS Logic)
# ==========================================

user_email = st.session_state['user_email']
credits_left = init_user_credits(user_email)

# --- Sidebar ---
with st.sidebar:
    st.title("🎓 QuickAssign Pro")
    st.success(f"User: {user_email}")
    st.metric(label="Credits Left", value=credits_left)
    
    st.markdown("---")
    if st.button("🚪 Logout"):
        st.session_state['logged_in'] = False
        st.rerun()

# --- Paywall Check ---
if credits_left <= 0:
    st.error("⚠️ You have 0 Credits left!")
    st.image("https://cdn-icons-png.flaticon.com/512/1012/1012698.png", width=100)
    st.markdown("### ⚡ Upgrade to Premium")
    st.write("Unlock unlimited assignments for just $5/month.")
    st.button("💳 Buy Credits Now (Demo)")
    st.stop()

# --- Application ---
st.title("🚀 AI Assignment Generator")
st.caption("Generate high-quality academic papers in seconds.")

col1, col2 = st.columns([2, 1])
with col1:
    topic = st.text_input("📚 Assignment Topic", placeholder="e.g. History of AI")
with col2:
    level = st.selectbox("Level", ["High School", "Undergrad", "Masters"])

tone = st.selectbox("Writing Tone", ["Academic", "Simple", "Professional"])

# --- Generation Logic ---
if st.button("✨ Generate Assignment (1 Credit)"):
    if not topic:
        st.error("Please enter a topic!")
    else:
        if deduct_credit(user_email):
            with st.spinner("🤖 AI is writing & formatting..."):
                try:
                    # Better Prompting
                    prompt = (
                        f"Write a {tone} tone, {level} level academic assignment on: '{topic}'. "
                        "Include Introduction, Headings, and Conclusion. "
                        "Do NOT use emojis. Write roughly 800 words."
                    )
                    
                    model = genai.GenerativeModel('gemini-flash-latest')
                    response = model.generate_content(prompt)
                    
                    # Store result
                    st.session_state['result'] = response.text
                    st.session_state['topic'] = topic
                    
                    st.success(f"Done! 1 Credit deducted. Remaining: {credits_left - 1}")
                    time.sleep(1)
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"AI Error: {e}")
        else:
            st.error("Transaction Failed! Please contact support.")

# --- Result & Download ---
if 'result' in st.session_state:
    st.markdown("---")
    st.subheader("📄 Preview")
    
    st.markdown(f"<div class='result-card'>{st.session_state['result']}</div>", unsafe_allow_html=True)
    
    # PDF Button
    pdf_bytes = create_pdf(st.session_state['result'], st.session_state['topic'])
    st.download_button(
        label="📥 Download as PDF",
        data=pdf_bytes,
        file_name=f"{st.session_state['topic']}.pdf",
        mime="application/pdf",
        type="primary"
    )
