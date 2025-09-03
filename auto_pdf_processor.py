"""
Automated PDF Processor for Power BI Integration
Watches for new PDF files and processes them automatically
"""

import os
import time
import json
import base64
import pandas as pd
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Import your ETL agents
from agents.extraction_agent import ExtractionAgent
from agents.mapping_agent import MappingAgent
from agents.cleaning_agent import CleaningAgent
from agents.analysis_agent import AnalysisAgent

class PDFProcessor:
    """Handles PDF processing and data preparation for Power BI"""
    
    def __init__(self, output_dir="powerbi_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize ETL agents
        self.extraction_agent = ExtractionAgent()
        self.mapping_agent = MappingAgent()
        self.cleaning_agent = CleaningAgent()
        self.analysis_agent = AnalysisAgent()
        
        # Create subdirectories
        (self.output_dir / "transactions").mkdir(exist_ok=True)
        (self.output_dir / "summary").mkdir(exist_ok=True)
        (self.output_dir / "analysis").mkdir(exist_ok=True)
        (self.output_dir / "processed_pdfs").mkdir(exist_ok=True)
    
    def process_pdf(self, pdf_path):
        """Process a single PDF and generate Power BI ready data"""
        try:
            pdf_path = Path(pdf_path)
            filename = pdf_path.stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            print(f"Processing PDF: {filename}")
            
            # Process through ETL pipeline
            extracted_df = self.extraction_agent.extract_from_pdf(str(pdf_path))
            
            if extracted_df.empty:
                print(f"No data extracted from {filename}")
                return False
            
            # Map transactions
            mapped_df = self.mapping_agent.map_transactions(extracted_df)
            
            # Clean data
            cleaned_df = self.cleaning_agent.clean_transactions(mapped_df)
            
            # Generate analysis
            analysis_results = self.analysis_agent.analyze_finances(cleaned_df)
            
            # Prepare Power BI data
            powerbi_data = self._prepare_powerbi_data(cleaned_df, analysis_results, filename)
            
            # Save processed data
            self._save_powerbi_data(powerbi_data, filename, timestamp)
            
            # Move processed PDF
            processed_pdf_path = self.output_dir / "processed_pdfs" / f"{filename}_{timestamp}.pdf"
            import shutil
            shutil.copy2(pdf_path, processed_pdf_path)
            
            print(f"Successfully processed {filename}")
            return True
            
        except Exception as e:
            print(f"Error processing {pdf_path}: {str(e)}")
            return False
    
    def _prepare_powerbi_data(self, cleaned_df, analysis_results, filename):
        """Prepare data in Power BI friendly format"""
        return {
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
                "filename": filename,
                "total_transactions": len(cleaned_df),
                "processing_timestamp": datetime.now().isoformat(),
                "date_range": {
                    "start": cleaned_df['date'].min().strftime('%Y-%m-%d'),
                    "end": cleaned_df['date'].max().strftime('%Y-%m-%d')
                }
            }
        }
    
    def _save_powerbi_data(self, powerbi_data, filename, timestamp):
        """Save data in various formats for Power BI consumption"""
        base_filename = f"{filename}_{timestamp}"
        
        # Save transactions as CSV
        try:
            transactions_df = pd.DataFrame(powerbi_data['transactions'])
            transactions_csv_path = self.output_dir / "transactions" / f"{base_filename}.csv"
            transactions_df.to_csv(transactions_csv_path, index=False)
        except Exception as e:
            print(f"Error saving transactions: {str(e)}")
            # Try to fix the data structure
            if 'transactions' in powerbi_data:
                transactions = powerbi_data['transactions']
                if transactions and isinstance(transactions, list):
                    # Ensure all items are dictionaries
                    cleaned_transactions = []
                    for item in transactions:
                        if isinstance(item, dict):
                            cleaned_transactions.append(item)
                        else:
                            print(f"Skipping non-dict item: {type(item)}")
                    
                    if cleaned_transactions:
                        transactions_df = pd.DataFrame(cleaned_transactions)
                        transactions_csv_path = self.output_dir / "transactions" / f"{base_filename}.csv"
                        transactions_df.to_csv(transactions_csv_path, index=False)
                        print(f"Transactions saved after cleaning: {len(cleaned_transactions)} records")
        
        # Save summary metrics as CSV
        summary_data = powerbi_data['summary']
        summary_df = pd.DataFrame([{
            'metric': 'Total Income',
            'value': summary_data.get('total_income', 0),
            'currency': 'INR',
            'filename': filename
        }, {
            'metric': 'Total Expenses',
            'value': summary_data.get('total_expenses', 0),
            'currency': 'INR',
            'filename': filename
        }, {
            'metric': 'Net Income',
            'value': summary_data.get('net_income', 0),
            'currency': 'INR',
            'filename': filename
        }, {
            'metric': 'Savings Rate',
            'value': summary_data.get('savings_rate', 0),
            'currency': 'Percentage',
            'filename': filename
        }])
        
        summary_csv_path = self.output_dir / "summary" / f"{base_filename}.csv"
        summary_df.to_csv(summary_csv_path, index=False)
        
        # Save full analysis as JSON
        analysis_json_path = self.output_dir / "analysis" / f"{base_filename}.json"
        with open(analysis_json_path, 'w') as f:
            json.dump(powerbi_data, f, indent=2, default=str)
        
        # Create Power BI data source file
        self._create_powerbi_datasource(base_filename)
        
        print(f"Data saved for Power BI: {base_filename}")
    
    def _create_powerbi_datasource(self, base_filename):
        """Create a Power BI data source configuration file"""
        config = {
            "data_sources": {
                "transactions": f"transactions/{base_filename}.csv",
                "summary": f"summary/{base_filename}.csv",
                "analysis": f"analysis/{base_filename}.json"
            },
            "refresh_timestamp": datetime.now().isoformat(),
            "instructions": "Use these CSV files as data sources in Power BI"
        }
        
        config_path = self.output_dir / f"{base_filename}_powerbi_config.json"
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
    
    def process_directory(self, directory_path):
        """Process all PDFs in a directory"""
        directory = Path(directory_path)
        pdf_files = list(directory.glob("*.pdf"))
        
        print(f"Found {len(pdf_files)} PDF files to process")
        
        for pdf_file in pdf_files:
            self.process_pdf(pdf_file)
        
        print("Directory processing completed")

class PDFWatcher(FileSystemEventHandler):
    """Watches for new PDF files and processes them automatically"""
    
    def __init__(self, processor, watch_directory):
        self.processor = processor
        self.watch_directory = Path(watch_directory)
        self.processed_files = set()
    
    def on_created(self, event):
        if hasattr(event, 'is_file') and event.is_file and event.src_path.endswith('.pdf'):
            pdf_path = Path(event.src_path)
            
            # Wait a bit for file to be fully written
            time.sleep(2)
            
            if pdf_path not in self.processed_files:
                print(f"New PDF detected: {pdf_path.name}")
                self.processor.process_pdf(pdf_path)
                self.processed_files.add(pdf_path)
    
    def on_moved(self, event):
        if hasattr(event, 'is_file') and event.is_file and event.dest_path.endswith('.pdf'):
            pdf_path = Path(event.dest_path)
            
            if pdf_path not in self.processed_files:
                print(f"PDF moved to watch directory: {pdf_path.name}")
                self.processor.process_pdf(pdf_path)
                self.processed_files.add(pdf_path)

def main():
    """Main function to run the automated PDF processor"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Automated PDF Processor for Power BI")
    parser.add_argument("--watch", help="Directory to watch for new PDFs")
    parser.add_argument("--process", help="Directory to process all existing PDFs")
    parser.add_argument("--output", default="powerbi_data", help="Output directory for processed data")
    
    args = parser.parse_args()
    
    # Initialize processor
    processor = PDFProcessor(args.output)
    
    if args.process:
        # Process existing PDFs
        print(f"Processing existing PDFs in: {args.process}")
        processor.process_directory(args.process)
    
    if args.watch:
        # Watch for new PDFs
        print(f"Watching directory for new PDFs: {args.watch}")
        
        event_handler = PDFWatcher(processor, args.watch)
        observer = Observer()
        observer.schedule(event_handler, args.watch, recursive=False)
        observer.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            print("Stopping PDF watcher...")
        
        observer.join()
    
    if not args.watch and not args.process:
        print("Please specify --watch or --process option")
        print("Example: python auto_pdf_processor.py --watch ./pdf_folder")
        print("Example: python auto_pdf_processor.py --process ./pdf_folder")

if __name__ == "__main__":
    main()
