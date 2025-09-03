"""
Helper utility functions for the financial dashboard
"""

import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from typing import Dict, List, Optional, Tuple
import io
import base64

def format_currency(amount: float, currency: str = "₹") -> str:
    """
    Format amount as currency string
    
    Args:
        amount: Amount to format
        currency: Currency symbol
        
    Returns:
        Formatted currency string
    """
    if pd.isna(amount) or amount == 0:
        return f"{currency}0.00"
    
    if abs(amount) >= 10000000:  # 1 crore
        return f"{currency}{amount/10000000:.2f}Cr"
    elif abs(amount) >= 100000:  # 1 lakh
        return f"{currency}{amount/100000:.2f}L"
    elif abs(amount) >= 1000:  # 1 thousand
        return f"{currency}{amount/1000:.1f}K"
    else:
        return f"{currency}{amount:,.2f}"

def format_percentage(value: float) -> str:
    """
    Format value as percentage
    
    Args:
        value: Value to format (0-1 or 0-100)
        
    Returns:
        Formatted percentage string
    """
    if pd.isna(value):
        return "0.00%"
    
    # Convert to percentage if value is between 0-1
    if 0 <= value <= 1:
        value = value * 100
    
    return f"{value:.2f}%"

def create_metric_card(title: str, value: str, delta: Optional[str] = None, 
                      help_text: Optional[str] = None) -> None:
    """
    Create a metric card using Streamlit
    
    Args:
        title: Metric title
        value: Metric value
        delta: Change indicator
        help_text: Help text for the metric
    """
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.metric(
            label=title,
            value=value,
            delta=delta,
            help=help_text
        )

def create_summary_cards(summary_data: Dict) -> None:
    """
    Create summary metric cards
    
    Args:
        summary_data: Summary metrics dictionary
    """
    if not summary_data:
        return
    
    # Create 4 columns for key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_metric_card(
            "Total Income",
            format_currency(summary_data.get('total_income', 0)),
            help_text="Total money received"
        )
    
    with col2:
        create_metric_card(
            "Total Expenses",
            format_currency(summary_data.get('total_expenses', 0)),
            help_text="Total money spent"
        )
    
    with col3:
        create_metric_card(
            "Net Income",
            format_currency(summary_data.get('net_income', 0)),
            help_text="Income minus expenses"
        )
    
    with col4:
        create_metric_card(
            "Savings Rate",
            format_percentage(summary_data.get('savings_rate', 0)),
            help_text="Percentage of income saved"
        )

def create_income_expense_chart(income_data: Dict, expense_data: Dict) -> go.Figure:
    """
    Create income vs expense comparison chart
    
    Args:
        income_data: Income analysis data
        expense_data: Expense analysis data
        
    Returns:
        Plotly figure object
    """
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Monthly Income', 'Monthly Expenses', 'Income vs Expenses', 'Category Breakdown'),
        specs=[[{"type": "bar"}, {"type": "bar"}],
               [{"type": "bar"}, {"type": "pie"}]]
    )
    
    # Monthly Income
    if 'monthly_income' in income_data and income_data['monthly_income']:
        months = list(income_data['monthly_income'].keys())
        income_values = list(income_data['monthly_income'].values())
        
        fig.add_trace(
            go.Bar(x=months, y=income_values, name='Income', marker_color='green'),
            row=1, col=1
        )
    
    # Monthly Expenses
    if 'monthly_expenses' in expense_data and expense_data['monthly_expenses']:
        months = list(expense_data['monthly_expenses'].keys())
        expense_values = list(expense_data['monthly_expenses'].values())
        
        fig.add_trace(
            go.Bar(x=months, y=expense_values, name='Expenses', marker_color='red'),
            row=1, col=2
        )
    
    # Income vs Expenses comparison
    if 'monthly_income' in income_data and 'monthly_expenses' in expense_data:
        months = list(set(list(income_data['monthly_income'].keys()) + 
                        list(expense_data['monthly_expenses'].keys())))
        months.sort()
        
        income_series = [income_data['monthly_income'].get(m, 0) for m in months]
        expense_series = [expense_data['monthly_expenses'].get(m, 0) for m in months]
        
        fig.add_trace(
            go.Bar(x=months, y=income_series, name='Income', marker_color='green'),
            row=2, col=1
        )
        fig.add_trace(
            go.Bar(x=months, y=expense_series, name='Expenses', marker_color='red'),
            row=2, col=1
        )
    
    # Category breakdown pie chart
    if 'expenses_by_category' in expense_data and expense_data['expenses_by_category']:
        categories = list(expense_data['expenses_by_category'].keys())
        amounts = [expense_data['expenses_by_category'][cat]['sum'] for cat in categories]
        
        fig.add_trace(
            go.Pie(labels=categories, values=amounts, name='Expenses by Category'),
            row=2, col=2
        )
    
    fig.update_layout(
        height=600,
        showlegend=True,
        title_text="Financial Overview"
    )
    
    return fig

def create_trend_chart(trends_data: Dict) -> go.Figure:
    """
    Create trends analysis chart
    
    Args:
        trends_data: Trends analysis data
        
    Returns:
        Plotly figure object
    """
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Monthly Trends', 'Day of Week Patterns'),
        vertical_spacing=0.1
    )
    
    # Monthly trends
    if 'monthly_trends' in trends_data and trends_data['monthly_trends']:
        months = list(trends_data['monthly_trends'].keys())
        amounts = [trends_data['monthly_trends'][m]['amount'] for m in months]
        
        fig.add_trace(
            go.Scatter(x=months, y=amounts, mode='lines+markers', name='Net Amount'),
            row=1, col=1
        )
    
    # Day of week patterns
    if 'day_of_week_patterns' in trends_data and trends_data['day_of_week_patterns']:
        days = list(trends_data['day_of_week_patterns'].keys())
        amounts = [trends_data['day_of_week_patterns'][d]['amount'] for d in days]
        
        fig.add_trace(
            go.Bar(x=days, y=amounts, name='Amount by Day'),
            row=2, col=1
        )
    
    fig.update_layout(
        height=500,
        showlegend=True,
        title_text="Financial Trends Analysis"
    )
    
    return fig

def create_insights_cards(insights: List[Dict]) -> None:
    """
    Create insight cards
    
    Args:
        insights: List of insight dictionaries
    """
    if not insights:
        st.info("No insights available for the current data.")
        return
    
    st.subheader("💡 Financial Insights")
    
    for i, insight in enumerate(insights):
        with st.expander(f"{insight.get('title', 'Insight')}"):
            st.write(f"**{insight.get('description', '')}**")
            st.metric("Value", insight.get('value', 'N/A'))
            st.info(f"**Recommendation:** {insight.get('recommendation', '')}")

def create_recommendations_cards(recommendations: List[Dict]) -> None:
    """
    Create recommendation cards
    
    Args:
        recommendations: List of recommendation dictionaries
    """
    if not recommendations:
        st.info("No recommendations available for the current data.")
        return
    
    st.subheader("🎯 Financial Recommendations")
    
    for i, rec in enumerate(recommendations):
        priority_color = {
            'high': '🔴',
            'medium': '🟡',
            'low': '🟢'
        }.get(rec.get('priority', 'medium'), '🟡')
        
        with st.expander(f"{priority_color} {rec.get('title', 'Recommendation')}"):
            st.write(f"**{rec.get('description', '')}**")
            st.success(f"**Action:** {rec.get('action', '')}")

def export_dataframe(df: pd.DataFrame, filename: str = "financial_data") -> str:
    """
    Export DataFrame to various formats
    
    Args:
        df: DataFrame to export
        filename: Base filename
        
    Returns:
        Download link string
    """
    # Create Excel file
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Transactions', index=False)
        
        # Add summary sheet
        summary_data = {
            'Metric': ['Total Transactions', 'Date Range', 'Total Income', 'Total Expenses', 'Net Income'],
            'Value': [
                len(df),
                f"{df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}",
                format_currency(df[df['type'] == 'CR']['amount'].sum()),
                format_currency(df[df['type'] == 'DR']['amount'].sum()),
                format_currency(df[df['type'] == 'CR']['amount'].sum() - df[df['type'] == 'DR']['amount'].sum())
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
    
    output.seek(0)
    
    # Create download button
    b64 = base64.b64encode(output.read()).decode()
    href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="{filename}.xlsx">Download Excel File</a>'
    
    return href

def create_data_quality_indicators(cleaning_summary: Dict) -> None:
    """
    Create data quality indicator cards
    
    Args:
        cleaning_summary: Data cleaning summary
    """
    if not cleaning_summary:
        return
    
    st.subheader("🔍 Data Quality")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        quality_score = cleaning_summary.get('cleaning_quality_score', 0)
        color = 'green' if quality_score > 0.8 else 'orange' if quality_score > 0.6 else 'red'
        
        st.metric(
            "Data Quality Score",
            f"{quality_score:.1%}",
            help="Overall data quality score based on completeness and consistency"
        )
    
    with col2:
        st.metric(
            "Total Transactions",
            cleaning_summary.get('total_transactions', 0),
            help="Total number of transactions processed"
        )
    
    with col3:
        st.metric(
            "Issues Found",
            cleaning_summary.get('issues_found', 0),
            help="Number of data quality issues identified and addressed"
        )

def create_transaction_table(df: pd.DataFrame, max_rows: int = 100) -> None:
    """
    Create transaction data table
    
    Args:
        df: Transaction DataFrame
        max_rows: Maximum rows to display
    """
    if df.empty:
        st.info("No transaction data available.")
        return
    
    st.subheader("📊 Transaction Details")
    
    # Show only essential columns for display
    display_columns = ['date', 'description', 'amount', 'type', 'category', 'subcategory']
    available_columns = [col for col in display_columns if col in df.columns]
    
    display_df = df[available_columns].copy()
    
    # Format date column
    if 'date' in display_df.columns:
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
    
    # Format amount column
    if 'amount' in display_df.columns:
        display_df['amount'] = display_df['amount'].apply(lambda x: format_currency(x))
    
    # Show limited rows with option to see more
    if len(display_df) > max_rows:
        st.write(f"Showing first {max_rows} transactions out of {len(display_df)} total")
        display_df = display_df.head(max_rows)
    
    st.dataframe(display_df, use_container_width=True)
    
    # Show full data option
    if len(df) > max_rows:
        if st.button("Show All Transactions"):
            st.dataframe(display_df, use_container_width=True)

def create_category_breakdown_chart(category_data: Dict) -> go.Figure:
    """
    Create category breakdown chart
    
    Args:
        category_data: Category analysis data
        
    Returns:
        Plotly figure object
    """
    if not category_data or 'category_breakdown' not in category_data:
        return go.Figure()
    
    categories = list(category_data['category_breakdown'].keys())
    amounts = [category_data['category_breakdown'][cat]['amount'] for cat in categories]
    
    fig = go.Figure(data=[go.Pie(
        labels=categories,
        values=amounts,
        hole=0.3,
        textinfo='label+percent',
        textposition='outside'
    )])
    
    fig.update_layout(
        title="Spending by Category",
        height=400,
        showlegend=True
    )
    
    return fig

def create_monthly_savings_chart(monthly_data: Dict) -> go.Figure:
    """
    Create monthly savings rate chart
    
    Args:
        monthly_data: Monthly analysis data
        
    Returns:
        Plotly figure object
    """
    if not monthly_data or 'monthly_savings_rate' not in monthly_data:
        return go.Figure()
    
    months = list(monthly_data['monthly_savings_rate'].keys())
    savings_rates = list(monthly_data['monthly_savings_rate'].values())
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=months,
        y=savings_rates,
        mode='lines+markers',
        name='Savings Rate',
        line=dict(color='blue', width=3),
        marker=dict(size=8)
    ))
    
    # Add horizontal line at 20% (recommended savings rate)
    fig.add_hline(y=20, line_dash="dash", line_color="green", 
                  annotation_text="20% - Recommended Savings Rate")
    
    fig.update_layout(
        title="Monthly Savings Rate Trend",
        xaxis_title="Month",
        yaxis_title="Savings Rate (%)",
        height=400,
        showlegend=True
    )
    
    return fig

def validate_file_upload(uploaded_file) -> bool:
    """
    Validate uploaded file
    
    Args:
        uploaded_file: Streamlit uploaded file object
        
    Returns:
        True if valid, False otherwise
    """
    if uploaded_file is None:
        return False
    
    # Check file type
    allowed_types = ['application/pdf']
    if uploaded_file.type not in allowed_types:
        st.error("Please upload a PDF file.")
        return False
    
    # Check file size (max 10MB)
    if uploaded_file.size > 10 * 1024 * 1024:
        st.error("File size too large. Please upload a file smaller than 10MB.")
        return False
    
    return True

def create_processing_status(step: str, status: str, details: str = "") -> None:
    """
    Create processing status indicator
    
    Args:
        step: Processing step name
        status: Status (success, error, processing)
        details: Additional details
    """
    status_icons = {
        'success': '✅',
        'error': '❌',
        'processing': '⏳'
    }
    
    status_colors = {
        'success': 'green',
        'error': 'red',
        'processing': 'blue'
    }
    
    icon = status_icons.get(status, '❓')
    color = status_colors.get(status, 'gray')
    
    st.markdown(f"{icon} **{step}**: {details}")
    
    if status == 'processing':
        st.progress(0.5)
    elif status == 'success':
        st.success(f"✅ {step} completed successfully")
    elif status == 'error':
        st.error(f"❌ {step} failed: {details}")
