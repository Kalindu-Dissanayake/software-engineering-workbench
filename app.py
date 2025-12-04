import streamlit as st
import time
import os
import json
from dotenv import load_dotenv

# 1. Load Environment Variables
load_dotenv()

# 2. Import Logic
try:
    from ai_service import call_ai_architect
except ImportError:
    st.error("CRITICAL ERROR: Could not find 'ai_service.py'. Please ensure it is in the same directory.")
    st.stop()

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Software Architect Workbench",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Professional Report Look ---
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    h1 { color: #2c3e50; }
    h2, h3 { color: #34495e; }
    .stButton button { width: 100%; border-radius: 5px; height: 3em; font-weight: bold; }
    .metric-card { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); margin-bottom: 10px; }
    div[data-testid="stExpander"] { background-color: #ffffff; border-radius: 5px; }
    </style>
    """, unsafe_allow_html=True)

# --- Sidebar: Settings ---
with st.sidebar:
    st.header("⚙️ Workbench Configuration")
    
    # API Status Indicator (No input field needed)
    if os.getenv("GOOGLE_API_KEY"):
        st.success("✅ API Key Loaded from .env")
    else:
        st.error("❌ API Key Missing. Please add GOOGLE_API_KEY to your .env file.")
        
    st.divider()
    
    st.subheader("Architectural Constraints")
    preferred_style = st.selectbox(
        "Preferred Style",
        ["AI Decides", "Microservices", "Monolithic", "Event-Driven", "Serverless", "Service-Oriented Architecture (SOA)"]
    )
    
    cloud_provider = st.selectbox("Target Cloud", ["AWS", "Google Cloud Platform", "Azure", "On-Premise"])

# --- Main UI Layout ---
st.title("🏗️ Software Engineering Workbench")
st.caption("CS 5212 - Software Architecture Concepts - Group Project | MSc. in Data Science and AI | University of Moratuwa")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("1. User Requirements")
    user_requirements = st.text_area(
        "Describe the system you want to build:",
        height=200,
        placeholder="e.g., I need a telemedicine platform where patients can book video appointments with doctors. It needs to be HIPAA compliant, store large X-ray files, and handle 5,000 concurrent users during flu season."
    )

with col2:
    st.subheader("2. Analysis Parameters")
    scalability = st.slider("Scalability", 0, 10, 7)
    security = st.slider("Security", 0, 10, 8)
    budget = st.select_slider("Complexity Budget", options=["Low (MVP)", "Medium", "High (Enterprise)"])

# --- Generation Logic ---
if st.button("🚀 Generate Solution Architecture", type="primary"):
    
    # Validation
    if not os.getenv("GOOGLE_API_KEY"):
        st.error("❌ API Key is missing. Check your .env file.")
    elif not user_requirements:
        st.error("❌ Please enter user requirements.")
    else:
        
        # 1. Show Loading State (Progress Bar UX)
        progress_text = "🤖 AI Architect is analyzing requirements..."
        my_bar = st.progress(0, text=progress_text)
        
        try:
            # Fake progress steps for better UX feeling
            for percent_complete in range(0, 40, 10):
                time.sleep(0.1)
                my_bar.progress(percent_complete, text="Analyzing functional requirements...")
            
            # 2. Call the AI Service (The Brain)
            # Note: We don't pass api_key here anymore, the service handles it.
            result = call_ai_architect(
                user_requirements, 
                scalability, 
                security, 
                budget, 
                preferred_style
            )
            
            my_bar.progress(80, text="Drafting diagrams...")
            time.sleep(0.2)
            my_bar.progress(100, text="Architecture Generated!")
            time.sleep(0.5)
            my_bar.empty()

            # 3. Error Handling from AI Service
            if "error" in result:
                st.error(f"AI Error: {result['error']}")
                if "raw_text" in result:
                    with st.expander("View Raw AI Response (Debug)"):
                        st.code(result["raw_text"])
            else:
                # 4. Success! Display Results
                st.success(f"Architecture Designed: {result.get('architecture_style', 'Custom')}")
                
                # Create Tabs for the Report
                tab_diag, tab_stack, tab_analysis = st.tabs(["📐 Diagram & Visuals", "🛠️ Tech Stack", "📋 Requirement Analysis"])
                
                # --- TAB 1: DIAGRAM ---
                with tab_diag:
                    col_d1, col_d2 = st.columns([3, 1])
                    with col_d1:
                        st.subheader("Component Diagram")
                        diagram_code = result.get('diagram_code', '')
                        if diagram_code:
                            try:
                                st.graphviz_chart(diagram_code)
                            except Exception as e:
                                st.error(f"Could not render diagram. Syntax error in DOT code: {e}")
                                st.code(diagram_code)
                        else:
                            st.warning("No diagram code generated.")
                            
                    with col_d2:
                        st.subheader("Architectural Reasoning")
                        for point in result.get('reasoning', []):
                            st.info(point)

                # --- TAB 2: TECH STACK ---
                with tab_stack:
                    stack = result.get('tech_stack', {})
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.markdown("### Frontend")
                        st.write(stack.get('frontend', 'N/A'))
                    with c2:
                        st.markdown("### Backend")
                        st.write(stack.get('backend', 'N/A'))
                    with c3:
                        st.markdown("### Database")
                        st.write(stack.get('database', 'N/A'))
                    
                    st.divider()
                    st.markdown("**Infrastructure Strategy:**")
                    st.write(f"Cloud Provider: {cloud_provider}")
                    if 'infrastructure' in stack:
                        st.write(f"AI Suggestion: {stack['infrastructure']}")

                # --- TAB 3: ANALYSIS (Evidence for Report) ---
                with tab_analysis:
                    analysis = result.get('analysis', {})
                    
                    st.subheader("Functional Requirements")
                    if analysis.get('functional'):
                        for item in analysis.get('functional', []):
                            st.markdown(f"- ✅ {item}")
                    else:
                        st.write("No functional requirements listed.")
                        
                    st.subheader("Non-Functional Requirements")
                    if analysis.get('non_functional'):
                        for item in analysis.get('non_functional', []):
                            st.markdown(f"- 🛡️ {item}")
                    else:
                        st.write("No non-functional requirements listed.")
                    
                    st.divider()
                    with st.expander("View Raw JSON Response (For Report Appendix)"):
                        st.json(result)

        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")