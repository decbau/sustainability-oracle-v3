import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
import json
from datetime import datetime

# 1. UI Setup & Custom CSS (Final Design Polish)
st.set_page_config(page_title="SustAInability Oracle", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #ffffff; }
    .stMetric { background: #f9fafb; border: 1px solid #e5e7eb; padding: 15px; border-radius: 12px; }
    .stMetric label { color: #4b5563 !important; font-weight: 700 !important; }
    .stMetric div[data-testid="stMetricValue"] { color: #111827 !important; font-weight: 800 !important; }
    .conclusion-box { background: #f5f3ff; border-left: 5px solid #4f46e5; padding: 20px; border-radius: 8px; margin-bottom: 25px; color: #1e1b4b; }
    .red-flag-card { background: #fff1f2; border-radius: 12px; padding: 15px; margin-bottom: 10px; border: 1px solid #fecaca; color: #991b1b; }
    .green-zone-card { background: #f0fdf4; border-radius: 12px; padding: 15px; margin-bottom: 10px; border: 1px solid #bbf7d0; color: #166534; }
    .source-label { font-size: 0.75em; font-weight: bold; background: #e5e7eb; padding: 2px 6px; border-radius: 4px; margin-top: 8px; display: inline-block; color: #374151; border: 1px solid #d1d5db; }
    .custom-header { font-weight: 800; font-size: 1.8em; letter-spacing: -1px; color: #111827; margin-bottom: 20px; }
    .deadline-text { color: #ef4444; font-weight: bold; font-size: 0.85em; margin-top: 10px; }
    </style>
""", unsafe_allow_html=True)

# 2. Sidebar Navigation & Deadline Logic
with st.sidebar:
    st.title("🍃 Oracle Terminal")
    api_key = st.text_input("Gemini API Key", type="password")
    company_name = st.text_input("Company Entity", placeholder="e.g. ExxonMobil")
    jurisdiction = st.selectbox("Target Jurisdiction", ["California", "New York", "Texas"])
    
    if jurisdiction == "California":
        deadline = datetime(2026, 12, 31)
        days_left = (deadline - datetime.now()).days
        st.markdown(f'<div class="deadline-text">⚠️ CA SB 253 DEADLINE: {days_left} Days Remaining</div>', unsafe_allow_html=True)
    
    st.divider()
    st.info("The Oracle now provides specific page citations for all audit findings.")

# 3. Main Interface
st.markdown(f'<div class="custom-header">Sust<span style="color:#22c55e">AI</span>nability Oracle <span style="font-size:0.8em">🍃</span></div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader("Upload Audit Target (PDF)", type="pdf")

if st.button("GENERATE INTERACTIVE ANALYSIS"):
    if not api_key or not uploaded_file or not company_name:
        st.warning("Please provide API Key, Company Name, and PDF.")
    else:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash') 

        with st.spinner("Oracle is auditing and mapping page references..."):
            try:
                # Extract Text with Page Numbers
                doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                context = ""
                for i, page in enumerate(doc):
                    context += f"[PAGE {i+1}] {page.get_text()}"
                    if len(context) > 50000: break # Safety cutoff

                # Prompting for Citation JSON
                prompt = f"""
                You are a Senior ESG Auditor for {company_name}. 
                Analyze the text and provide specific page citations for every Red Flag and Green Zone item.
                Return ONLY a JSON object:
                {{
                  "state": {{"score": 0-100, "conclusion": "str", "recommend": "str", "red": [["Finding", "Page #"]], "green": [["Finding", "Page #"]]}},
                  "gri": {{"score": 0-100, "conclusion": "str", "recommend": "str", "red": [["Finding", "Page #"]], "green": [["Finding", "Page #"]]}},
                  "nz": {{"score": 0-100, "conclusion": "str", "recommend": "str", "red": [["Finding", "Page #"]], "green": [["Finding", "Page #"]]}}
                }}
                TEXT: {context}
                """

                response = model.generate_content(prompt)
                res_text = response.text.replace('```json', '').replace('```', '').strip()
                st.session_state['audit_results'] = json.loads(res_text)
                st.session_state['run_complete'] = True

            except Exception as e:
                st.error(f"Analysis failed. Error: {e}")

# 4. Display Results (The Clickable Interactive Section)
if st.session_state.get('run_complete'):
    data = st.session_state['audit_results']
    st.divider()
    
    # 3 Metrics Boxes
    col1, col2, col3 = st.columns(3)
    col1.metric(f"{jurisdiction} Compliance", f"{data['state']['score']}%")
    col2.metric("GRI Standards", f"{data['gri']['score']}%")
    col3.metric("Net Zero Alignment", f"{data['nz']['score']}%")

    st.markdown("---")

    # Clickable Framework Tabs
    framework = st.pills(
        "Select Framework Analysis:",
        options=["State Framework", "GRI Standards", "Net Zero Pathway"],
        default="State Framework"
    )

    if framework == "State Framework":
        res = data['state']
        f_title = f"{jurisdiction} Regulatory Audit"
    elif framework == "GRI Standards":
        res = data['gri']
        f_title = "GRI Global Reporting Analysis"
    else:
        res = data['nz']
        f_title = "Net Zero Strategy Audit"

    st.markdown(f"#### {f_title}")
    
    st.markdown(f"""
        <div class="conclusion-box">
            <strong>Conclusion:</strong> {res['conclusion']}<br><br>
            <strong>Oracle Recommendation:</strong> {res['recommend']}
        </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<p style="font-weight:800; color:#991b1b; margin-bottom:10px;">⊗ Red Flags (Missing)</p>', unsafe_allow_html=True)
        for red, pg in res['red']:
            st.markdown(f'<div class="red-flag-card">{red}<br><span class="source-label">Source: {pg}</span></div>', unsafe_allow_html=True)
    
    with c2:
        st.markdown('<p style="font-weight:800; color:#166534; margin-bottom:10px;">⊙ Green Zone (Verified)</p>', unsafe_allow_html=True)
        for green, pg in res['green']:
            st.markdown(f'<div class="green-zone-card">{green}<br><span class="source-label">Source: {pg}</span></div>', unsafe_allow_html=True)
else:
    st.info("System Ready. Please upload a report and provide your Oracle credentials to begin.")