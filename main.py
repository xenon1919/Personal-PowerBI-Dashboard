"""
Personal Financial Dashboard
Main Streamlit application that orchestrates ETL agents and provides financial insights
"""

import streamlit as st
import pandas as pd
import logging
import os
import tempfile
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

# Import ETL agents
from agents.extraction_agent import ExtractionAgent
from agents.mapping_agent import MappingAgent
from agents.cleaning_agent import CleaningAgent
from agents.analysis_agent import AnalysisAgent

# Import utility functions
from utils.helpers import (
    create_summary_cards, create_income_expense_chart, create_trend_chart,
    create_insights_cards, create_recommendations_cards, export_dataframe,
    create_data_quality_indicators, create_transaction_table,
    create_category_breakdown_chart, create_monthly_savings_chart,
    validate_file_upload, create_processing_status
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Personal Financial Dashboard",
    page_icon="💵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main dashboard application"""
    
    # Header
    st.markdown('<h1 class="main-header">Personal Financial Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("Data Upload")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload HDFC Bank Statement (PDF)",
            type=['pdf'],
            help="Upload your HDFC bank statement PDF to analyze your finances"
        )
        
        # Processing options
        st.header("Processing Options")
        enable_auto_categorization = st.checkbox("Enable Auto-Categorization", value=True)
        enable_data_cleaning = st.checkbox("Enable Data Cleaning", value=True)
        enable_advanced_analysis = st.checkbox("Enable Advanced Analysis", value=True)
        
        # Export options
        st.header("Export Options")
        export_format = st.selectbox(
            "Export Format",
            ["Excel", "CSV", "JSON"],
            help="Choose format for exporting processed data"
        )
        
        st.markdown("---")
        st.markdown("**Dashboard Features:**")
        st.markdown("• Financial Overview")
        st.markdown("• Spending Analysis")
        st.markdown("• Smart Insights")
        st.markdown("• Interactive Charts")
        st.markdown("• Data Quality Metrics")
    
    # Main content area
    if uploaded_file is not None:
        # Validate file
        if not validate_file_upload(uploaded_file):
            st.stop()
        
        # Initialize ETL agents
        extraction_agent = ExtractionAgent()
        mapping_agent = MappingAgent()
        cleaning_agent = CleaningAgent()
        analysis_agent = AnalysisAgent()
        
        # Create tabs for different views
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Dashboard", "Analysis", "Data Quality", "Transactions", "Export"
        ])
        
        # Process the PDF
        with st.spinner("Processing your financial data..."):
            try:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    pdf_path = tmp_file.name
                
                # ETL Pipeline
                st.info("Starting ETL Pipeline...")
                
                # 1. Extraction
                with tab1:
                    create_processing_status("Data Extraction", "processing", "Extracting data from PDF...")
                
                extracted_df = extraction_agent.extract_from_pdf(pdf_path)
                extraction_summary = extraction_agent.get_extraction_summary()
                
                if extracted_df.empty:
                    st.error("No data could be extracted from the PDF. Please check the file format.")
                    st.stop()
                
                with tab1:
                    create_processing_status("Data Extraction", "success", f"Extracted {len(extracted_df)} transactions")
                
                # 2. Mapping (if enabled)
                if enable_auto_categorization:
                    with tab1:
                        create_processing_status("Transaction Mapping", "processing", "Categorizing transactions...")
                    
                    mapped_df = mapping_agent.map_transactions(extracted_df)
                    mapping_summary = mapping_agent.get_mapping_summary(mapped_df)
                    
                    with tab1:
                        create_processing_status("Transaction Mapping", "success", f"Mapped {mapping_summary['mapped_transactions']} transactions")
                else:
                    mapped_df = extracted_df.copy()
                    mapping_summary = None
                
                # 3. Cleaning (if enabled)
                if enable_data_cleaning:
                    with tab1:
                        create_processing_status("Data Cleaning", "processing", "Cleaning and validating data...")
                    
                    cleaned_df = cleaning_agent.clean_transactions(mapped_df)
                    cleaning_summary = cleaning_agent.get_cleaning_summary(cleaned_df)
                    quality_report = cleaning_agent.generate_data_quality_report(cleaned_df)
                    
                    with tab1:
                        create_processing_status("Data Cleaning", "success", f"Cleaned {cleaning_summary['cleaned_transactions']} transactions")
                else:
                    cleaned_df = mapped_df.copy()
                    cleaning_summary = None
                    quality_report = None
                
                # 4. Analysis (if enabled)
                if enable_advanced_analysis:
                    with tab1:
                        create_processing_status("Financial Analysis", "processing", "Generating insights and analysis...")
                    
                    analysis_results = analysis_agent.analyze_finances(cleaned_df)
                    
                    with tab1:
                        create_processing_status("Financial Analysis", "success", "Analysis completed")
                else:
                    analysis_results = None
                
                # Clean up temporary file
                os.unlink(pdf_path)
                
                st.success("ETL Pipeline completed successfully!")
                
            except Exception as e:
                st.error(f"Error during processing: {str(e)}")
                logger.error(f"Processing error: {str(e)}")
                st.stop()
        
        # Dashboard Tab
        with tab1:
            st.header("Financial Dashboard")
            
            if analysis_results and 'summary' in analysis_results:
                # Summary metrics
                create_summary_cards(analysis_results['summary'])
                
                # Charts
                if 'income_analysis' in analysis_results and 'expense_analysis' in analysis_results:
                    st.subheader("Financial Overview")
                    overview_chart = create_income_expense_chart(
                        analysis_results['income_analysis'],
                        analysis_results['expense_analysis']
                    )
                    st.plotly_chart(overview_chart, use_container_width=True)
                
                # Trends
                if 'trends' in analysis_results:
                    st.subheader("Trends Analysis")
                    trends_chart = create_trend_chart(analysis_results['trends'])
                    st.plotly_chart(trends_chart, use_container_width=True)
                
                # Insights and Recommendations
                if 'insights' in analysis_results:
                    create_insights_cards(analysis_results['insights'])
                
                if 'recommendations' in analysis_results:
                    create_recommendations_cards(analysis_results['recommendations'])
            else:
                st.info("Enable Advanced Analysis to see detailed insights.")
        
        # Analysis Tab
        with tab2:
            st.header("Detailed Analysis")
            
            if analysis_results:
                # Income Analysis
                if 'income_analysis' in analysis_results:
                    st.subheader("Income Analysis")
                    income_data = analysis_results['income_analysis']
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Total Income", f"₹{income_data.get('total_income', 0):,.2f}")
                        st.metric("Income Transactions", income_data.get('income_transactions', 0))
                    
                    with col2:
                        st.metric("Average Income", f"₹{income_data.get('avg_income_per_transaction', 0):,.2f}")
                        if 'income_distribution' in income_data:
                            st.metric("Income Range", f"₹{income_data['income_distribution']['min']:,.2f} - ₹{income_data['income_distribution']['max']:,.2f}")
                    
                    # Top income sources
                    if 'top_income_sources' in income_data:
                        st.subheader("Top Income Sources")
                        income_df = pd.DataFrame(income_data['top_income_sources'])
                        st.dataframe(income_df, use_container_width=True)
                
                # Expense Analysis
                if 'expense_analysis' in analysis_results:
                    st.subheader("Expense Analysis")
                    expense_data = analysis_results['expense_analysis']
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Total Expenses", f"₹{expense_data.get('total_expenses', 0):,.2f}")
                        st.metric("Expense Transactions", expense_data.get('expense_transactions', 0))
                    
                    with col2:
                        st.metric("Average Expense", f"₹{expense_data.get('avg_expense_per_transaction', 0):,.2f}")
                        st.metric("Daily Average", f"₹{expense_data.get('avg_daily_expense', 0):,.2f}")
                    
                    # Top expenses
                    if 'top_expenses' in expense_data:
                        st.subheader("Top Expenses")
                        expense_df = pd.DataFrame(expense_data['top_expenses'])
                        st.dataframe(expense_df, use_container_width=True)
                
                # Category Analysis
                if 'category_breakdown' in analysis_results:
                    st.subheader("Category Breakdown")
                    category_data = analysis_results['category_breakdown']
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        category_chart = create_category_breakdown_chart(category_data)
                        st.plotly_chart(category_chart, use_container_width=True)
                    
                    with col2:
                        if 'top_categories' in category_data:
                            st.subheader("Top Spending Categories")
                            top_cats_df = pd.DataFrame(category_data['top_categories'])
                            st.dataframe(top_cats_df, use_container_width=True)
                
                # Monthly Analysis
                if 'monthly_analysis' in analysis_results:
                    st.subheader("Monthly Patterns")
                    monthly_data = analysis_results['monthly_analysis']
                    
                    savings_chart = create_monthly_savings_chart(monthly_data)
                    st.plotly_chart(savings_chart, use_container_width=True)
                    
                    # Monthly summary
                    col1, col2 = st.columns(2)
                    with col1:
                        if monthly_data.get('best_month'):
                            st.success(f"**Best Month:** {monthly_data['best_month']}")
                        if monthly_data.get('worst_month'):
                            st.error(f"**Challenging Month:** {monthly_data['worst_month']}")
                    
                    with col2:
                        if 'seasonal_patterns' in monthly_data:
                            st.subheader("Seasonal Patterns")
                            seasonal_df = pd.DataFrame([
                                {'Season': season, 'Amount': amount}
                                for season, amount in monthly_data['seasonal_patterns'].items()
                            ])
                            st.dataframe(seasonal_df, use_container_width=True)
            else:
                st.info("Enable Advanced Analysis to see detailed analysis.")
        
        # Data Quality Tab
        with tab3:
            st.header("Data Quality & Validation")
            
            if cleaning_summary:
                create_data_quality_indicators(cleaning_summary)
                
                if quality_report and 'recommendations' in quality_report:
                    st.subheader("Data Quality Recommendations")
                    for rec in quality_report['recommendations']:
                        st.info(f"{rec}")
            
            if mapping_summary:
                st.subheader("Categorization Quality")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(
                        "Mapping Accuracy",
                        f"{mapping_summary.get('mapping_accuracy', 0):.1%}",
                        help="Percentage of transactions successfully categorized"
                    )
                
                with col2:
                    st.metric(
                        "Total Mapped",
                        mapping_summary.get('mapped_transactions', 0),
                        help="Number of transactions with categories assigned"
                    )
                
                with col3:
                    st.metric(
                        "Validation Rate",
                        f"{mapping_summary.get('validation_summary', {}).get('validation_rate', 0):.1%}",
                        help="Percentage of mappings that passed validation"
                    )
                
                # Category distribution
                if 'category_distribution' in mapping_summary:
                    st.subheader("Category Distribution")
                    cat_dist_df = pd.DataFrame([
                        {'Category': cat, 'Count': count}
                        for cat, count in mapping_summary['category_distribution'].items()
                    ])
                    st.dataframe(cat_dist_df, use_container_width=True)
        
        # Transactions Tab
        with tab4:
            st.header("Transaction Details")
            
            # Filters
            col1, col2, col3 = st.columns(3)
            
            with col1:
                transaction_type_filter = st.selectbox(
                    "Transaction Type",
                    ["All", "CREDIT", "DEBIT"],
                    help="Filter by transaction type"
                )
            
            with col2:
                if 'category' in cleaned_df.columns:
                    categories = ['All'] + list(cleaned_df['category'].dropna().unique())
                    category_filter = st.selectbox("Category", categories)
                else:
                    category_filter = "All"
            
            with col3:
                date_range = st.date_input(
                    "Date Range",
                    value=(cleaned_df['date'].min().date(), cleaned_df['date'].max().date()),
                    help="Filter by date range"
                )
            
            # Apply filters
            filtered_df = cleaned_df.copy()
            
            if transaction_type_filter != "All":
                filtered_df = filtered_df[filtered_df['transaction_type'] == transaction_type_filter]
            
            if category_filter != "All" and 'category' in filtered_df.columns:
                filtered_df = filtered_df[filtered_df['category'] == category_filter]
            
            if len(date_range) == 2:
                start_date, end_date = date_range
                filtered_df = filtered_df[
                    (filtered_df['date'].dt.date >= start_date) &
                    (filtered_df['date'].dt.date <= end_date)
                ]
            
            # Show filtered results
            st.info(f"Showing {len(filtered_df)} transactions (filtered from {len(cleaned_df)} total)")
            
            create_transaction_table(filtered_df)
        
        # Export Tab
        with tab5:
            st.header("Export Data")
            
                        # Export options
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Export Processed Data")
                if st.button("Export to Excel"):
                    if not cleaned_df.empty:
                        # Create download link
                        download_link = export_dataframe(cleaned_df, "financial_dashboard_data")
                        st.markdown(download_link, unsafe_allow_html=True)
                    else:
                        st.error("No data to export")
                
                if st.button("Export to CSV"):
                    if not cleaned_df.empty:
                        csv = cleaned_df.to_csv(index=False)
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name="financial_dashboard_data.csv",
                            mime="text/csv"
                        )
                    else:
                        st.error("No data to export")
            
            with col2:
                st.subheader("Export Analysis Results")
                if analysis_results:
                    if st.button("Export Analysis (JSON)"):
                        import json
                        analysis_json = json.dumps(analysis_results, indent=2, default=str)
                        st.download_button(
                            label="Download Analysis",
                            data=analysis_json,
                            file_name="financial_analysis.json",
                            mime="application/json"
                        )
                else:
                    st.info("Enable Advanced Analysis to export analysis results")
            
            # Data summary
            st.subheader("Export Summary")
            if not cleaned_df.empty:
                summary_stats = {
                    'Metric': ['Total Transactions', 'Date Range', 'Total Income', 'Total Expenses', 'Net Income'],
                    'Value': [
                        len(cleaned_df),
                        f"{cleaned_df['date'].min().strftime('%Y-%m-%d')} to {cleaned_df['date'].max().strftime('%Y-%m-%d')}",
                                        f"₹{cleaned_df[cleaned_df['transaction_type'] == 'CREDIT']['amount'].sum():,.2f}",
                f"₹{cleaned_df[cleaned_df['transaction_type'] == 'DEBIT']['amount'].sum():,.2f}",
                f"₹{cleaned_df[cleaned_df['transaction_type'] == 'CREDIT']['amount'].sum() - cleaned_df[cleaned_df['transaction_type'] == 'DEBIT']['amount'].sum():,.2f}"
                    ]
                }
                summary_df = pd.DataFrame(summary_stats)
                st.dataframe(summary_df, use_container_width=True)
    
    else:
        # Welcome screen
        st.markdown("""
        ## Welcome to Your Personal Financial Dashboard!
        
        This dashboard helps you analyze your HDFC bank statements and gain valuable financial insights.
        
        ### What You Can Do:
        - **Upload PDF Statements**: Simply upload your HDFC bank statement PDF
        - **Automatic Categorization**: Smart AI categorizes your transactions
        - **Financial Insights**: Get actionable insights about your spending patterns
        - **Interactive Charts**: Visualize your financial data with beautiful charts
        - **Export Data**: Download your processed data in various formats
        
        ### How It Works:
        1. **Upload** your HDFC bank statement PDF
        2. **Process** data through our intelligent ETL pipeline
        3. **Analyze** your finances with AI-powered insights
        4. **Visualize** your data with interactive charts
        5. **Export** your results for further analysis
        
        ### Features:
        - **Multi-Agent ETL Pipeline**: Separate agents for extraction, mapping, cleaning, and analysis
        - **Smart Categorization**: Intelligent transaction categorization with customizable rules
        - **Data Quality Assurance**: Ensures accurate aggregation and categorization
        - **Comprehensive Analysis**: Income, expenses, trends, and recommendations
        - **Beautiful Visualizations**: Interactive charts and graphs
        
        ### Get Started:
        Upload your HDFC bank statement PDF using the file uploader in the sidebar!
        """)
        
        # Sample data preview (if available)
        if os.path.exists("Dummy Hdfc Data.pdf"):
            st.info("**Tip**: You have a sample PDF file in your directory. Try uploading 'Dummy Hdfc Data.pdf' to see the dashboard in action!")

if __name__ == "__main__":
    main()
