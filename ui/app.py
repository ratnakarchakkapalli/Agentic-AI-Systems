"""
Streamlit Web UI for Data Analysis Agentic System
Interactive interface for demonstrating the multi-agent system capabilities
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config
from utils.logger import setup_logger

# Page configuration
st.set_page_config(
    page_title="Data Analysis Agentic System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .metric-card {
        background-color: #e1f5fe;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .status-success {
        color: #4caf50;
        font-weight: bold;
    }
    .status-error {
        color: #f44336;
        font-weight: bold;
    }
    .status-warning {
        color: #ff9800;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'orchestrator' not in st.session_state:
        try:
            config = Config()
            st.session_state.orchestrator = DataAnalysisOrchestrator(config)
            st.session_state.config = config
        except Exception as e:
            st.error(f"Failed to initialize system: {str(e)}")
            st.stop()
    
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    
    if 'workflow_status' not in st.session_state:
        st.session_state.workflow_status = None
    
    if 'data_path' not in st.session_state:
        st.session_state.data_path = None
    
    if 'show_results' not in st.session_state:
        st.session_state.show_results = False

def render_header():
    """Render the main header"""
    st.markdown('<h1 class="main-header">🤖 Data Analysis Agentic System</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Multi-Agent System for Comprehensive Data Analysis using CrewAI
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render the sidebar with system information and controls"""
    st.sidebar.title("🎛️ System Control")
    
    # System status
    st.sidebar.subheader("System Status")
    if st.session_state.orchestrator:
        st.sidebar.success("✅ System Ready")
    else:
        st.sidebar.error("❌ System Error")
    
    # Agent status
    st.sidebar.subheader("Agent Status")
    agents = [
        ("Controller Agent", "🎯"),
        ("Data Cleaning Agent", "🧹"),
        ("Statistical Agent", "📊"),
        ("Visualization Agent", "📈")
    ]
    
    for agent_name, emoji in agents:
        st.sidebar.markdown(f"{emoji} **{agent_name}**")
        st.sidebar.markdown("Status: Active")
    
    # Tools status
    st.sidebar.subheader("Tools Status")
    tools = [
        ("Data Profiler (Custom)", "🔍"),
        ("Web Search Tool", "🌐"),
        ("Data Processing Tool", "⚙️"),
        ("Report Generator", "📋")
    ]
    
    for tool_name, emoji in tools:
        st.sidebar.markdown(f"{emoji} **{tool_name}**")
        st.sidebar.markdown("Status: Ready")

def render_file_upload():
    """Render file upload section"""
    st.header("📁 Data Upload")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a dataset file",
            type=['csv', 'xlsx', 'json'],
            help="Upload your dataset for analysis. Supported formats: CSV, Excel, JSON"
        )
        
        if uploaded_file is not None:
            # Save uploaded file
            upload_dir = Path("data")
            upload_dir.mkdir(exist_ok=True)
            
            file_path = upload_dir / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            st.success(f"✅ File uploaded successfully: {uploaded_file.name}")
            st.session_state.data_path = str(file_path)
            
            # Preview data
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(file_path)
                elif uploaded_file.name.endswith('.xlsx'):
                    df = pd.read_excel(file_path)
                elif uploaded_file.name.endswith('.json'):
                    df = pd.read_json(file_path)
                
                st.subheader("📋 Data Preview")
                st.dataframe(df.head(), use_container_width=True)
                
                # Basic info
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Rows", f"{len(df):,}")
                with col2:
                    st.metric("Columns", len(df.columns))
                with col3:
                    st.metric("Missing Values", f"{df.isnull().sum().sum():,}")
                with col4:
                    st.metric("Memory (MB)", f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f}")
                
            except Exception as e:
                st.error(f"Error reading file: {str(e)}")
    
    with col2:
        st.subheader("📊 Sample Datasets")
        if st.button("🏠 Use Housing Data"):
            data_path = create_sample_dataset("housing")
            if data_path:
                st.session_state.data_path = data_path
        if st.button("📈 Use Sales Data"):
            data_path = create_sample_dataset("sales")
            if data_path:
                st.session_state.data_path = data_path
        if st.button("👥 Use Customer Data"):
            data_path = create_sample_dataset("customer")
            if data_path:
                st.session_state.data_path = data_path
        if st.button("📊 Use Default Dataset"):
            data_path = create_sample_dataset("housing")
            if data_path:
                st.session_state.data_path = data_path
    
    # Return the data path from session state
    return st.session_state.data_path

def create_sample_dataset(dataset_type):
    """Load existing sample datasets for demonstration"""
    
    # Define paths for existing sample files
    if dataset_type == "housing":
        file_path = "data/sample_dataset.csv"  # Original sample dataset
    elif dataset_type == "sales":
        file_path = "data/sample_sales_data.csv"  # Sales data we created
    else:  # customer or default
        file_path = "data/sample_dataset.csv"  # Default to original
    
    # Check if the file exists
    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        # File exists and has content
        try:
            df = pd.read_csv(file_path)
            st.success(f"✅ Sample {dataset_type} dataset loaded! ({len(df)} rows, {len(df.columns)} columns)")
            return file_path
        except Exception as e:
            st.error(f"❌ Error loading sample dataset: {str(e)}")
            return None
    else:
        st.error(f"❌ Sample {dataset_type} dataset not found at {file_path}")
        st.info("Please make sure the sample data files exist in the data/ directory")
        return None

def render_analysis_configuration():
    """Render analysis configuration options"""
    st.header("⚙️ Analysis Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        analysis_type = st.selectbox(
            "Analysis Type",
            ["comprehensive", "descriptive", "exploratory", "advanced"],
            help="Choose the type of analysis to perform"
        )
        
        include_profiling = st.checkbox("Include Data Profiling", value=True)
        include_cleaning = st.checkbox("Include Data Cleaning", value=True)
        
    with col2:
        include_statistics = st.checkbox("Include Statistical Analysis", value=True)
        include_visualization = st.checkbox("Include Visualizations", value=True)
        generate_report = st.checkbox("Generate Report", value=True)
    
    return {
        "analysis_type": analysis_type,
        "include_profiling": include_profiling,
        "include_cleaning": include_cleaning,
        "include_statistics": include_statistics,
        "include_visualization": include_visualization,
        "generate_report": generate_report
    }

def render_analysis_execution(data_path, config):
    """Render analysis execution section"""
    st.header("🚀 Analysis Execution")
    
    if st.button("▶️ Run Analysis", type="primary", use_container_width=True):
        if data_path:
            progress_placeholder = st.empty()
            status_placeholder = st.empty()
            
            with st.spinner("Running analysis..."):
                try:
                    # Create progress tracking
                    progress_bar = progress_placeholder.progress(0)
                    status_placeholder.info("🎯 Initializing workflow...")
                    
                    # Run analysis
                    results = st.session_state.orchestrator.run_analysis(
                        data_path=data_path,
                        analysis_type=config["analysis_type"],
                        custom_config=config
                    )
                    
                    progress_bar.progress(100)
                    
                    if results.get("status") == "success":
                        if results.get("demo_mode") or "workflow_results" in results:
                            status_placeholder.success("✅ Analysis completed successfully! (Demo Mode)")
                        else:
                            status_placeholder.success("✅ Analysis completed successfully!")
                        st.session_state.analysis_results = results
                        st.session_state.show_results = True
                        time.sleep(1)  # Brief pause to show success message
                        progress_placeholder.empty()
                        status_placeholder.empty()
                    else:
                        status_placeholder.error(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")
                        
                except Exception as e:
                    import traceback
                    status_placeholder.error(f"❌ Analysis failed: {str(e)}")
                    st.error(traceback.format_exc())
        else:
            st.error("Please upload a dataset first!")

def render_workflow_status():
    """Render workflow status monitoring"""
    if st.session_state.analysis_results:
        st.header("📊 Workflow Status")
        
        results = st.session_state.analysis_results
        # Get the workflow results
        if results.get("demo_mode") or "workflow_results" in results:
            workflow_results = results.get("workflow_results", {})
            profiling_data_source = workflow_results
        else:
            workflow_results = results.get("results", {})
            profiling_data_source = results
        
        # Get metadata
        metadata = results.get("workflow_metadata", {})
        if not metadata and results.get("demo_mode"):
            # Demo mode structure
            metadata = {
                "analysis_type": results.get("analysis_type", "comprehensive"),
                "start_time": results.get("timestamp", ""),
                "processing_time": "Demo Mode",
                "steps_completed": ["data_profiling", "data_cleaning", "statistical_analysis", "visualization", "report_generation"],
                "demo_mode": True
            }
        
        # Status overview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Status", "✅ Complete" if results.get("status") == "success" else "❌ Failed")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Duration", metadata.get("duration", "N/A"))
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Steps Completed", f"{len(metadata.get('steps_completed', []))}/6")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            # Get quality score from profiling results
            quality_score = 0
            profiling_data = profiling_data_source.get("profiling", {})
            if isinstance(profiling_data, str):
                try:
                    profiling_data = json.loads(profiling_data)
                    quality_score = profiling_data.get("data_quality_score", 0)
                except:
                    quality_score = 0
            elif isinstance(profiling_data, dict):
                quality_score = profiling_data.get("data_quality_score", 0)
            st.metric("Quality Score", f"{quality_score:.1f}/100")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Detailed step status
        st.subheader("Step-by-Step Progress")
        steps = metadata.get("steps_completed", [])
        
        step_info = {
            "workflow_planning": ("🎯", "Workflow Planning"),
            "data_profiling": ("🔍", "Data Profiling"),
            "data_cleaning": ("🧹", "Data Cleaning"),
            "statistical_analysis": ("📊", "Statistical Analysis"),
            "visualization": ("📈", "Visualization"),
            "report_generation": ("📋", "Report Generation")
        }
        
        for step_id, (emoji, step_name) in step_info.items():
            if step_id in steps:
                st.success(f"{emoji} {step_name} - Completed")
            else:
                st.error(f"{emoji} {step_name} - Not completed")

def render_results_dashboard():
    """Render comprehensive results dashboard"""
    if st.session_state.analysis_results:
        # Handle both demo mode and full mode result structures
        analysis_results = st.session_state.analysis_results
        if analysis_results.get("demo_mode") or "workflow_results" in analysis_results:
            # Demo mode structure
            results = analysis_results.get("workflow_results", {})
        else:
            # Full mode structure
            results = analysis_results.get("results", {})
        
        st.header("📈 Analysis Results")
        
        # Tabs for different result sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🔍 Data Profiling", 
            "🧹 Data Quality", 
            "📊 Statistics", 
            "📈 Visualizations", 
            "📋 Reports"
        ])
        
        with tab1:
            profiling_data = results.get("profiling", {})
            # Handle JSON string from demo mode
            if isinstance(profiling_data, str):
                try:
                    profiling_data = json.loads(profiling_data)
                except json.JSONDecodeError:
                    profiling_data = {}
            render_profiling_results(profiling_data)
        
        with tab2:
            render_cleaning_results(results.get("cleaning", {}))
        
        with tab3:
            render_statistical_results(results.get("statistical", {}))
        
        with tab4:
            render_visualization_results(results.get("visualization", {}))
        
        with tab5:
            render_report_results(results.get("report", {}))

def render_profiling_results(profiling_results):
    """Render data profiling results"""
    if not profiling_results or "error" in profiling_results:
        st.error("Data profiling results not available")
        return
    
    st.subheader("📊 Dataset Overview")
    
    overview = profiling_results.get("dataset_overview", {})
    quality_score = profiling_results.get("data_quality_score", 0)
    
    if overview:
        col1, col2, col3, col4, col5 = st.columns(5)
        
        # Extract rows and columns from shape if nested
        shape_info = overview.get("shape", {})
        rows = shape_info.get("rows") if isinstance(shape_info, dict) else overview.get('rows', 0)
        columns = shape_info.get("columns") if isinstance(shape_info, dict) else overview.get('columns', 0)
        
        with col1:
            st.metric("Rows", f"{rows:,}")
        with col2:
            st.metric("Columns", columns)
        with col3:
            st.metric("Missing Values", f"{overview.get('missing_values_total', 0):,}")
        with col4:
            st.metric("Memory Usage", f"{overview.get('memory_usage_mb', 0):.1f} MB")
        with col5:
            st.metric("Quality Score", f"{quality_score:.1f}/100")
    
    # Data quality score
    quality_score = profiling_results.get("data_quality_score", 0)
    st.subheader("🎯 Data Quality Score")
    
    # Create gauge chart for quality score
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = quality_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Quality Score"},
        delta = {'reference': 80},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Quality issues
    quality_issues = profiling_results.get("quality_issues", [])
    if quality_issues:
        st.subheader("⚠️ Quality Issues")
        for issue in quality_issues:
            severity = issue.get("severity", "unknown")
            if severity == "high":
                st.error(f"🔴 **{issue.get('type', 'Unknown')}**: {issue.get('description', 'No description')}")
            elif severity == "medium":
                st.warning(f"🟡 **{issue.get('type', 'Unknown')}**: {issue.get('description', 'No description')}")
            else:
                st.info(f"🔵 **{issue.get('type', 'Unknown')}**: {issue.get('description', 'No description')}")

def render_cleaning_results(cleaning_results):
    """Render data cleaning results"""
    if not cleaning_results:
        st.info("Data cleaning results not available")
        return
    
    st.subheader("🧹 Data Cleaning Summary")
    
    if cleaning_results.get("status") == "completed":
        col1, col2, col3 = st.columns(3)
        
        original_shape = cleaning_results.get("original_shape", [0, 0])
        cleaned_shape = cleaning_results.get("cleaned_shape", [0, 0])
        
        with col1:
            st.metric("Original Rows", f"{original_shape[0]:,}")
        with col2:
            st.metric("Cleaned Rows", f"{cleaned_shape[0]:,}")
        with col3:
            st.metric("Missing Values Handled", cleaning_results.get("missing_values_handled", 0))
        
        st.success(f"✅ Data cleaning completed successfully")
        if cleaned_shape[0] != original_shape[0]:
            st.info(f"📊 Removed {original_shape[0] - cleaned_shape[0]} rows with issues")
    else:
        st.error("❌ Data cleaning failed or not completed")

def render_statistical_results(statistical_results):
    """Render statistical analysis results"""
    if not statistical_results:
        st.info("Statistical analysis results not available")
        return
    
    st.subheader("📊 Statistical Analysis Summary")
    
    if statistical_results.get("status") == "completed":
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Numeric Columns", statistical_results.get("numeric_columns", 0))
        with col2:
            st.metric("Categorical Columns", statistical_results.get("categorical_columns", 0))
        
        summary = statistical_results.get("summary", "No summary available")
        st.info(f"📈 {summary}")
        st.success("✅ Statistical analysis completed successfully")
    else:
        st.error("❌ Statistical analysis failed or not completed")

def render_visualization_results(viz_results):
    """Render visualization results"""
    if not viz_results:
        st.info("Visualization results not available")
        return
    
    st.subheader("📈 Visualization Summary")
    
    if viz_results.get("status") == "completed":
        charts_created = viz_results.get("charts_created", [])
        if charts_created:
            st.success(f"✅ {len(charts_created)} visualizations created successfully")
            
            for chart_name in charts_created:
                st.markdown(f"📊 **{chart_name.replace('_', ' ').title()}**")
        
        interactive_plots = viz_results.get("interactive_plots", [])
        if interactive_plots:
            st.info(f"🎨 {len(interactive_plots)} interactive visualizations generated")
            
        output_dir = viz_results.get("output_directory", "outputs/")
        st.info(f"📁 Visualizations saved to: {output_dir}")
    else:
        st.error("❌ Visualization generation failed or not completed")

def render_report_results(report_results):
    """Render report generation results"""
    if not report_results:
        st.info("Report generation results not available")
        return
    
    st.subheader("📋 Report Generation Summary")
    
    if report_results.get("status") == "completed":
        report_path = report_results.get("report_path", "")
        report_format = report_results.get("format", "json")
        
        st.success("✅ Analysis report generated successfully")
        
        if report_path:
            st.info(f"📄 Report saved as: `{report_path}` (Format: {report_format.upper()})")
            
            # If it's a JSON report, show a preview
            if report_format == "json" and os.path.exists(report_path):
                with st.expander("📖 View Report Preview"):
                    try:
                        with open(report_path, 'r') as f:
                            report_data = json.load(f)
                        
                        st.json({
                            "analysis_id": report_data.get("analysis_id", "N/A"),
                            "timestamp": report_data.get("timestamp", "N/A"),
                            "dataset_summary": report_data.get("dataset_summary", {}),
                            "demo_mode": report_data.get("demo_mode", False)
                        })
                    except Exception as e:
                        st.error(f"Could not preview report: {str(e)}")
    else:
        st.error("❌ Report generation failed or not completed")
    
    st.subheader("📋 Generated Reports")
    
    if report_results.get("status") == "success":
        report_path = report_results.get("report_path")
        json_path = report_results.get("json_summary_path")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if report_path and os.path.exists(report_path):
                st.success("✅ Markdown Report Generated")
                if st.button("📖 View Report"):
                    with open(report_path, 'r') as f:
                        report_content = f.read()
                    st.markdown(report_content)
        
        with col2:
            if json_path and os.path.exists(json_path):
                st.success("✅ JSON Summary Generated")
                if st.button("📊 View JSON Summary"):
                    with open(json_path, 'r') as f:
                        json_content = json.load(f)
                    st.json(json_content)

def render_agent_communication():
    """Render agent communication and coordination display"""
    st.header("🤖 Agent Communication")
    
    # Agent workflow visualization
    st.subheader("Agent Workflow")
    
    agents_info = [
        {
            "name": "Controller Agent",
            "role": "Orchestration & Decision Making",
            "status": "Active",
            "tasks": ["Workflow planning", "Task delegation", "Quality control"]
        },
        {
            "name": "Data Cleaning Agent", 
            "role": "Data Preprocessing",
            "status": "Active",
            "tasks": ["Missing value handling", "Outlier detection", "Data validation"]
        },
        {
            "name": "Statistical Analysis Agent",
            "role": "Statistical Computing",
            "status": "Active", 
            "tasks": ["Descriptive statistics", "Correlation analysis", "Hypothesis testing"]
        },
        {
            "name": "Visualization Agent",
            "role": "Data Visualization",
            "status": "Active",
            "tasks": ["Chart creation", "Interactive dashboards", "Visual insights"]
        }
    ]
    
    for agent in agents_info:
        with st.expander(f"🤖 {agent['name']}", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Role:** {agent['role']}")
                st.markdown(f"**Status:** {agent['status']}")
            
            with col2:
                st.markdown("**Tasks:**")
                for task in agent['tasks']:
                    st.markdown(f"• {task}")

def main():
    """Main Streamlit application"""
    
    # Initialize session state
    initialize_session_state()
    
    # Render header
    render_header()
    
    # Render sidebar
    render_sidebar()
    
    # Main content area
    data_path = render_file_upload()
    
    if data_path:
        config = render_analysis_configuration()
        render_analysis_execution(data_path, config)
    
    # Show workflow status if analysis has been run
    render_workflow_status()
    
    # Show results dashboard if analysis is complete
    render_results_dashboard()
    
    # Agent communication display
    render_agent_communication()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        <p>Data Analysis Agentic System | Built with CrewAI & Streamlit</p>
        <p>Demonstrates multi-agent orchestration for comprehensive data analysis</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
