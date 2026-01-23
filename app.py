import streamlit as st
import google.generativeai as genai
from fpdf import FPDF
import time

# ==========================================
# 1. PAGE CONFIG & STYLING (The "Make it Pretty" Part)
# ==========================================
st.set_page_config(page_title="QuickAssign Pro", page_icon="🎓", layout="wide")

# Custom CSS to remove "Boring" look
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background-color: #f8f9fa;
    }
    
    /* Title Styling */
    h1 {
        color: #1e3a8a;
        font-family: 'Helvetica', sans-serif;
        text-align: center;
    }
    
    /* Button Styling - Making them pop */
    .stButton>button {
        width: 100%;
        background-color: #2563eb;
        color: white;
        font-weight: bold;
        border-radius: 12px;
        padding: 15px;
        border: none;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #1d4ed8;
        transform: translateY(-2px);
    }
    
    /* Input Fields */
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 1px solid #cbd5e1;
    }
    
    /* Result Card */
    .result-card {
        background-color: white;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        margin-top: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. SETUP API
# ==========================================
# Apni API Key yahan dalein
API_KEY = st.secrets["GOOGLE_API_KEY"]
genai.configure(api_key=API_KEY)

# ==========================================
# 3. SIDEBAR & INPUTS
# ==========================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=100)
    st.title("⚙️ Controls")
    st.write("Customize your assignment here.")
    
    tone = st.selectbox("Writing Style", ["Academic & Formal", "Simple & Direct", "Critical Analysis", "Creative"])
    format_type = st.radio("Format", ["Essay Style", "Report (Headings)", "Bullet Points"])

# Main Header
st.markdown("<h1>🎓 QuickAssign AI <span style='color:#2563eb'>Pro</span></h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #64748b;'>Generate A+ Quality Assignments in Seconds</p>", unsafe_allow_html=True)

st.markdown("---")

# Input Section (Columns for better layout)
col1, col2 = st.columns([2, 1])

with col1:
    topic = st.text_input("📚 What is the Assignment Topic?", placeholder="e.g. Impact of AI on Jobs")

with col2:
    level = st.selectbox("🎓 Academic Level", ["High School", "Undergraduate", "Masters", "PhD"])

words = st.slider("📝 Word Count Target", 500, 3000, 1000, step=100)

# ==========================================
# 4. THE BRAIN (Better Prompt Engineering)
# ==========================================
def generate_smart_assignment(topic, level, words, tone, fmt):
    # Ye Prompt AI ko "Genius" banata hai
    prompt = f"""
    Act as a professional academic writer. Write a high-quality assignment on the topic: '{topic}'.
    
    **Constraints:**
    - Level: {level}
    - Word Count: Approx {words} words
    - Tone: {tone}
    - Format: {fmt}
    
    **Instructions for Quality:**
    1. Start with a strong 'Introduction' with a thesis statement.
    2. Use meaningful Headings and Subheadings (make them bold).
    3. Include real-world examples or case studies to support arguments.
    4. Write a critical 'Conclusion' summarizing key points.
    5. Do NOT use robotic language (like "In this essay I will..."). Write naturally.
    6. At the end, provide a list of 3-4 'References' (fictional but realistic style).
    """
    
    model = genai.GenerativeModel('gemini-flash-latest') # Auto-select best model
    return model.generate_content(prompt)

# ==========================================
# 5. EXECUTION
# ==========================================
if st.button("✨ Generate Assignment Now"):
    if not topic:
        st.error("⚠️ Please enter a topic first!")
    else:
        with st.spinner("🤖 Researching & Writing... (This looks cool)"):
            try:
                response = generate_smart_assignment(topic, level, words, tone, format_type)
                
                # Progress bar effect
                my_bar = st.progress(0)
                for percent_complete in range(100):
                    time.sleep(0.01)
                    my_bar.progress(percent_complete + 1)
                
                st.session_state['result'] = response.text
                st.session_state['topic'] = topic
                st.success("✅ Assignment Generated Successfully!")
                
            except Exception as e:
                st.error(f"Error: {e}")

# ==========================================
# 6. DISPLAY RESULTS (Beautifully)
# ==========================================
if 'result' in st.session_state:
    st.markdown(f"<div class='result-card'>", unsafe_allow_html=True)
    st.subheader(f"📄 Draft: {st.session_state['topic']}")
    
    # Text area for editing
    edited_text = st.text_area("Review & Edit Content", 
                               value=st.session_state['result'], 
                               height=600)
    st.markdown("</div>", unsafe_allow_html=True)
    
    # PDF Logic (Clean Version)
    def create_clean_pdf(text):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Arial", size=11)
        
        # Heading
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, f"Assignment: {st.session_state['topic']}", ln=True, align='C')
        pdf.ln(10)
        
        # Body
        pdf.set_font("Arial", size=11)
        # Unicode cleanup for PDF
        clean_text = text.encode('latin-1', 'ignore').decode('latin-1')
        pdf.multi_cell(0, 7, clean_text)
        return pdf.output(dest='S').encode('latin-1')

    # Download Button
    st.download_button(
        label="📥 Download Final PDF",
        data=create_clean_pdf(edited_text),
        file_name=f"{st.session_state['topic']}_Assignment.pdf",
        mime="application/pdf",
        type="primary"
    )