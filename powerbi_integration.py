"""
Power BI Integration Script for Financial Dashboard
This script processes PDF bank statements and returns data for Power BI consumption
"""

import pandas as pd
import os
import tempfile
import base64
from io import BytesIO

# Import your ETL agents
from agents.extraction_agent import ExtractionAgent
from agents.mapping_agent import MappingAgent
from agents.cleaning_agent import CleaningAgent
from agents.analysis_agent import AnalysisAgent

def process_pdf_for_powerbi(pdf_base64, pdf_filename):
    """
    Process PDF for Power BI consumption
    
    Args:
        pdf_base64: Base64 encoded PDF content
        pdf_filename: Name of the PDF file
    
    Returns:
        dict: Processed data in Power BI friendly format
    """
    try:
        # Decode base64 PDF
        pdf_content = base64.b64decode(pdf_base64)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(pdf_content)
            pdf_path = tmp_file.name
        
        # Initialize ETL agents
        extraction_agent = ExtractionAgent()
        mapping_agent = MappingAgent()
        cleaning_agent = CleaningAgent()
        analysis_agent = AnalysisAgent()
        
        # Process PDF through ETL pipeline
        extracted_df = extraction_agent.extract_from_pdf(pdf_path)
        
        if extracted_df.empty:
            return {"error": "No data extracted from PDF"}
        
        # Map transactions
        mapped_df = mapping_agent.map_transactions(extracted_df)
        
        # Clean data
        cleaned_df = cleaning_agent.clean_transactions(mapped_df)
        
        # Generate analysis
        analysis_results = analysis_agent.analyze_finances(cleaned_df)
        
        # Clean up temporary file
        os.unlink(pdf_path)
        
        # Prepare data for Power BI
        powerbi_data = {
            "transactions": cleaned_df.to_dict('records'),
            "summary": analysis_results.get('summary', {}),
            "income_analysis": analysis_results.get('income_analysis', {}),
            "expense_analysis": analysis_results.get('expense_analysis', {}),
            "category_breakdown": analysis_results.get('category_breakdown', {}),
            "monthly_analysis": analysis_results.get('monthly_analysis', {}),
            "trends": analysis_results.get('trends', {}),
            "insights": analysis_results.get('insights', []),
            "recommendations": analysis_results.get('recommendations', []),
            "processing_metadata": {
                "filename": pdf_filename,
                "total_transactions": len(cleaned_df),
                "date_range": {
                    "start": cleaned_df['date'].min().strftime('%Y-%m-%d'),
                    "end": cleaned_df['date'].max().strftime('%Y-%m-%d')
                }
            }
        }
        
        return powerbi_data
        
    except Exception as e:
        return {"error": f"Processing error: {str(e)}"}

def get_transactions_dataframe(pdf_base64, pdf_filename):
    """
    Returns transactions as a pandas DataFrame for Power BI
    
    Args:
        pdf_base64: Base64 encoded PDF content
        pdf_filename: Name of the PDF file
    
    Returns:
        pd.DataFrame: Cleaned transactions data
    """
    try:
        result = process_pdf_for_powerbi(pdf_base64, pdf_filename)
        
        if "error" in result:
            # Return empty DataFrame with error info
            error_df = pd.DataFrame({
                'error': [result['error']],
                'filename': [pdf_filename],
                'timestamp': [pd.Timestamp.now()]
            })
            return error_df
        
        # Convert transactions to DataFrame
        transactions_df = pd.DataFrame(result['transactions'])
        
        # Add processing metadata
        metadata = result['processing_metadata']
        transactions_df['source_filename'] = metadata['filename']
        transactions_df['processing_timestamp'] = pd.Timestamp.now()
        
        return transactions_df
        
    except Exception as e:
        error_df = pd.DataFrame({
            'error': [f"DataFrame conversion error: {str(e)}"],
            'filename': [pdf_filename],
            'timestamp': [pd.Timestamp.now()]
        })
        return error_df

def get_summary_metrics(pdf_base64, pdf_filename):
    """
    Returns summary metrics for Power BI
    
    Args:
        pdf_base64: Base64 encoded PDF content
        pdf_filename: Name of the PDF file
    
    Returns:
        pd.DataFrame: Summary metrics
    """
    try:
        result = process_pdf_for_powerbi(pdf_base64, pdf_filename)
        
        if "error" in result:
            return pd.DataFrame({'error': [result['error']]})
        
        summary = result['summary']
        metadata = result['processing_metadata']
        
        summary_df = pd.DataFrame([{
            'metric': 'Total Income',
            'value': summary.get('total_income', 0),
            'currency': 'INR',
            'filename': metadata['filename']
        }, {
            'metric': 'Total Expenses',
            'value': summary.get('total_expenses', 0),
            'currency': 'INR',
            'filename': metadata['filename']
        }, {
            'metric': 'Net Income',
            'value': summary.get('net_income', 0),
            'currency': 'INR',
            'filename': metadata['filename']
        }, {
            'metric': 'Savings Rate',
            'value': summary.get('savings_rate', 0),
            'currency': 'Percentage',
            'filename': metadata['filename']
        }])
        
        return summary_df
        
    except Exception as e:
        return pd.DataFrame({'error': [f"Summary error: {str(e)}"]})

# Power BI specific functions
def get_powerbi_transactions(pdf_base64, pdf_filename):
    """Power BI compatible function for transactions"""
    return get_transactions_dataframe(pdf_base64, pdf_filename)

def get_powerbi_summary(pdf_base64, pdf_filename):
    """Power BI compatible function for summary"""
    return get_summary_metrics(pdf_base64, pdf_filename)
