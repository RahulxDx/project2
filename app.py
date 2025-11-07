import streamlit as st
import pandas as pd
import json
import time
from datetime import datetime
import os
import sys

# Add the agents directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'agents'))

from master_agent import MasterAgent
from utils.pdf_generator import PDFGenerator

# Page configuration
st.set_page_config(
    page_title="Agentic AI for Drug Innovation Research",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">🧬 Agentic AI for Drug Innovation Research</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for project info
    with st.sidebar:
        st.header("📋 Project Information")
        st.info("""
        **System Overview:**
        - Multi-agent AI system for pharmaceutical research
        - Automated literature and data reviews
        - Patent landscape analysis
        - Clinical trials monitoring
        - Market intelligence integration
        """)
        
        st.header("🤖 Available Agents")
        agents_info = {
            "🧠 Master Agent": "Orchestrates the entire workflow",
            "📊 IQVIA Agent": "Therapy area trends and market data",
            "📈 EXIM Agent": "Import-export volume analysis",
            "📋 Patent Agent": "Patent landscape and expiry analysis",
            "🏥 Clinical Agent": "Clinical trials monitoring",
            "📚 Internal Agent": "Internal knowledge base search",
            "🌐 Web Agent": "External guidelines and news",
            "📄 Report Agent": "PDF report generation"
        }
        
        for agent, description in agents_info.items():
            st.text(f"{agent}: {description}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🔍 Research Query Input")
        
        # Input form
        with st.form("research_form"):
            molecule_name = st.text_input(
                "Enter molecule name or research query:",
                placeholder="e.g., 'Remdesivir', 'COVID-19 treatment', 'Oncology drugs'",
                help="Enter a drug molecule name, disease area, or research topic"
            )
            
            analysis_type = st.selectbox(
                "Select analysis type:",
                ["Comprehensive Analysis", "Patent Focus", "Clinical Trials Focus", "Market Intelligence Focus"]
            )
            
            submitted = st.form_submit_button("🚀 Run Analysis", use_container_width=True)
    
    with col2:
        st.header("📊 Quick Stats")
        st.metric("Total Agents", "8")
        st.metric("Data Sources", "6")
        st.metric("Analysis Time", "~60 seconds")
        
        # Sample queries
        st.header("💡 Sample Queries")
        sample_queries = [
            "Remdesivir",
            "COVID-19 treatment",
            "Oncology immunotherapy",
            "Alzheimer's drugs",
            "Diabetes medications"
        ]
        
        for query in sample_queries:
            if st.button(f"🔍 {query}", key=f"sample_{query}"):
                st.session_state.sample_query = query
    
    # Handle form submission
    if submitted and molecule_name:
        run_analysis(molecule_name, analysis_type)
    elif 'sample_query' in st.session_state:
        run_analysis(st.session_state.sample_query, "Comprehensive Analysis")
        del st.session_state.sample_query

def run_analysis(query, analysis_type):
    """Run the complete analysis workflow"""
    
    st.markdown("---")
    st.header(f"🔬 Analysis Results for: {query}")
    
    # Initialize progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Initialize master agent
    master_agent = MasterAgent()
    
    try:
        # Step 1: Initialize analysis
        status_text.text("🚀 Initializing analysis...")
        progress_bar.progress(10)
        time.sleep(1)
        
        # Step 2: Run master agent workflow
        status_text.text("🧠 Master Agent orchestrating workflow...")
        progress_bar.progress(20)
        
        # Get agent results
        agent_results = master_agent.orchestrate_analysis(query, analysis_type)
        progress_bar.progress(80)
        
        # Step 3: Display results
        status_text.text("📊 Generating reports and visualizations...")
        display_agent_results(agent_results)
        progress_bar.progress(90)
        
        # Step 4: Generate PDF report
        status_text.text("📄 Generating PDF report...")
        pdf_generator = PDFGenerator()
        pdf_path = pdf_generator.generate_report(query, agent_results)
        progress_bar.progress(100)
        
        # Final status
        status_text.markdown('<p class="success-message">✅ Analysis completed successfully!</p>', unsafe_allow_html=True)
        
        # Download button for PDF
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as pdf_file:
                st.download_button(
                    label="📥 Download Full Report (PDF)",
                    data=pdf_file.read(),
                    file_name=f"drug_analysis_{query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
    except Exception as e:
        st.error(f"❌ Error during analysis: {str(e)}")
        progress_bar.progress(0)
        status_text.text("Analysis failed. Please try again.")

def display_agent_results(agent_results):
    """Display results from all agents in an organized manner"""
    
    # Create tabs for different agent results
    tab_names = list(agent_results.keys())
    tabs = st.tabs(tab_names)
    
    for i, (agent_name, results) in enumerate(agent_results.items()):
        with tabs[i]:
            st.markdown(f'<div class="agent-card">', unsafe_allow_html=True)
            st.subheader(f"🤖 {agent_name}")
            
            if isinstance(results, dict):
                if 'summary' in results:
                    st.write("**Summary:**")
                    st.info(results['summary'])
                
                if 'data' in results and results['data'] is not None:
                    if isinstance(results['data'], pd.DataFrame):
                        st.write("**Data:**")
                        st.dataframe(results['data'], use_container_width=True)
                        
                        # Add visualization if data is available
                        if len(results['data']) > 0:
                            try:
                                # Simple bar chart for numeric columns
                                numeric_cols = results['data'].select_dtypes(include=['number']).columns
                                if len(numeric_cols) > 0:
                                    st.write("**Visualization:**")
                                    chart_data = results['data'][numeric_cols[:2]]  # Take first 2 numeric columns
                                    st.bar_chart(chart_data)
                            except:
                                pass
                    elif isinstance(results['data'], list):
                        st.write("**Results:**")
                        for item in results['data']:
                            st.write(f"• {item}")
                
                if 'insights' in results:
                    st.write("**Key Insights:**")
                    for insight in results['insights']:
                        st.write(f"💡 {insight}")
                
                if 'recommendations' in results:
                    st.write("**Recommendations:**")
                    for rec in results['recommendations']:
                        st.write(f"🎯 {rec}")
            
            elif isinstance(results, str):
                st.write(results)
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Summary section
    st.markdown("---")
    st.header("📋 Executive Summary")
    
    # Create a summary of all findings
    summary_data = []
    for agent_name, results in agent_results.items():
        if isinstance(results, dict) and 'summary' in results:
            summary_data.append({
                'Agent': agent_name,
                'Key Finding': results['summary'][:100] + "..." if len(results['summary']) > 100 else results['summary']
            })
    
    if summary_data:
        summary_df = pd.DataFrame(summary_data)
        st.dataframe(summary_df, use_container_width=True)

if __name__ == "__main__":
    main()