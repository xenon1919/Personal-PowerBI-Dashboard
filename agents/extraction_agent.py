"""
Extraction Agent - Handles PDF parsing and raw data extraction
"""

import pdfplumber
import re
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExtractionAgent:
    """Agent responsible for extracting transaction data from PDF bank statements"""
    
    def __init__(self):
        self.extraction_stats = {
            'total_pages': 0,
            'total_lines_processed': 0,
            'transactions_extracted': 0,
            'errors': 0
        }
    
    def extract_from_pdf(self, pdf_path: str) -> pd.DataFrame:
        """
        Extract transaction data from HDFC bank statement PDF
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            DataFrame with extracted transactions
        """
        logger.info(f"Starting extraction from PDF: {pdf_path}")
        
        transactions = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                self.extraction_stats['total_pages'] = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages):
                    logger.info(f"Processing page {page_num + 1}")
                    page_transactions = self._parse_page_transactions(page, page_num + 1)
                    transactions.extend(page_transactions)
                    
        except Exception as e:
            logger.error(f"Error opening PDF: {e}")
            self.extraction_stats['errors'] += 1
            return pd.DataFrame()
        
        if not transactions:
            logger.warning("No transactions extracted from PDF")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(transactions)
        
        # Clean and validate extracted data
        df = self._clean_extracted_data(df)
        
        self.extraction_stats['transactions_extracted'] = len(df)
        logger.info(f"Extraction completed. {len(df)} transactions extracted")
        
        return df
    
    def _parse_page_transactions(self, page, page_num: int) -> List[Dict[str, Any]]:
        """Parse transactions from a single page"""
        text = page.extract_text()
        if not text:
            return []
        
        lines = text.split('\n')
        self.extraction_stats['total_lines_processed'] += len(lines)
        
        transactions = []
        
        for line_num, line in enumerate(lines):
            # Skip header lines and account info
            if self._is_header_line(line) or self._is_summary_line(line):
                continue
            
            # Try to extract transaction from this line
            transaction = self._extract_transaction_from_line(line, line_num + 1, page_num)
            if transaction:
                transactions.append(transaction)
        
        return transactions
    
    def _extract_transaction_from_line(self, line: str, line_num: int, page_num: int) -> Optional[Dict[str, Any]]:
        """Extract transaction data from a single line"""
        try:
            # HDFC format: Date Description RefNo ValueDate Amount Balance
            # Pattern: DD/MM/YY followed by description, ref number, value date, amount, and balance
            
            # Look for date pattern at the beginning
            date_match = re.match(r'(\d{2}/\d{2}/\d{2})', line.strip())
            if not date_match:
                return None
            
            date_str = date_match.group(1)
            
            # Extract the rest of the line after the date
            remaining_line = line[8:].strip()
            
            # Look for amounts (transaction amount and balance)
            # Amounts are typically at the end of the line
            amount_pattern = r'([\d,]+\.\d{2})'
            amounts = re.findall(amount_pattern, remaining_line)
            
            if len(amounts) < 2:  # Need at least transaction amount and balance
                return None
            
            # Extract amounts from the end
            # Last amount is the closing balance
            # Second last is the transaction amount
            transaction_amount_str = amounts[-2].replace(',', '')
            balance_str = amounts[-1].replace(',', '')
            
            # Extract description (everything between date and amounts)
            # Remove amounts from the description
            description = remaining_line
            for amount in amounts:
                description = description.replace(amount, '').strip()
            
            # Clean up description
            description = re.sub(r'\s+', ' ', description).strip()
            
            # Parse date
            try:
                transaction_date = datetime.strptime(date_str, '%d/%m/%y')
            except ValueError:
                logger.warning(f"Invalid date format: {date_str}")
                return None
            
            # Parse amounts
            transaction_amount = float(transaction_amount_str)
            balance = float(balance_str)
            
            # Determine transaction type based on amount
            # In HDFC statements, positive amounts are usually credits (deposits)
            # Negative amounts or decreasing balance usually indicate debits (withdrawals)
            # However, since we're getting positive amounts, we need to determine type differently
            
            # Look at the description to determine if it's a withdrawal or deposit
            withdrawal_keywords = ['UPI', 'POS', 'ATM', 'DEBIT', 'WITHDRAWAL', 'PAYMENT', 'BILL', 'PURCHASE']
            deposit_keywords = ['CREDIT', 'DEPOSIT', 'SALARY', 'REFUND', 'REIMBURSEMENT', 'TPT', 'IMPS', 'NEFT', 'RTGS']
            
            description_upper = description.upper()
            
            # Check if it's likely a withdrawal
            is_withdrawal = any(keyword in description_upper for keyword in withdrawal_keywords)
            is_deposit = any(keyword in description_upper for keyword in deposit_keywords)
            
            if is_withdrawal and not is_deposit:
                transaction_type = "DEBIT"
                withdrawal_amount = transaction_amount
                deposit_amount = 0.0
            elif is_deposit and not is_withdrawal:
                transaction_type = "CREDIT"
                withdrawal_amount = 0.0
                deposit_amount = transaction_amount
            else:
                # Default based on amount size and description
                # Large amounts are usually deposits, small amounts are usually withdrawals
                if transaction_amount > 10000:  # Threshold for large amounts
                    transaction_type = "CREDIT"
                    withdrawal_amount = 0.0
                    deposit_amount = transaction_amount
                else:
                    transaction_type = "DEBIT"
                    withdrawal_amount = transaction_amount
                    deposit_amount = 0.0
            
            transaction = {
                'date': transaction_date,
                'description': description,
                'amount': transaction_amount,
                'transaction_type': transaction_type,
                'withdrawal_amount': withdrawal_amount,
                'deposit_amount': deposit_amount,
                'balance': balance,
                'reference_number': '',  # Could be extracted if needed
                'value_date': date_str,  # Using transaction date as value date
                'page_number': page_num,
                'line_number': line_num
            }
            
            return transaction
            
        except Exception as e:
            logger.warning(f"Error extracting transaction from line {line_num}: {e}")
            return None
    
    def _is_header_line(self, line: str) -> bool:
        """Check if line is a header or account information line"""
        header_patterns = [
            r'^PageNo\.:',
            r'^AccountBranch',
            r'^Address',
            r'^City',
            r'^M/S\.',
            r'^State',
            r'^HNO',
            r'^Phoneno\.',
            r'^ODLimit',
            r'^Currency',
            r'^Email',
            r'^CustID',
            r'^AccountNo',
            r'^A/COpenDate',
            r'^JOINTHOLDERS',
            r'^AccountStatus',
            r'^RTGS/NEFTIFSC',
            r'^Date\s+Narration',
            r'^Chq\./Ref\.No\.',
            r'^Value\s+Dt',
            r'^Withdrawal\s+Amt\.',
            r'^Deposit\s+Amt\.',
            r'^Closing\s+Balance'
        ]
        
        return any(re.search(pattern, line, re.IGNORECASE) for pattern in header_patterns)
    
    def _is_summary_line(self, line: str) -> bool:
        """Check if line is a summary or total line"""
        summary_patterns = [
            r'^\d+\.\d{2}\s+\d+\s+\d+\s+[\d,]+\.\d{2}\s+[\d,]+\.\d{2}\s+[\d,]+\.\d{2}$',
            r'^Total',
            r'^Balance\s+brought\s+forward',
            r'^Balance\s+carried\s+forward'
        ]
        
        return any(re.search(pattern, line, re.IGNORECASE) for pattern in summary_patterns)
    
    def _clean_extracted_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate extracted transaction data"""
        if df.empty:
            return df
        
        # Remove rows with invalid amounts
        df = df[df['amount'] > 0]
        
        # Remove rows with empty descriptions
        df = df[df['description'].str.strip() != '']
        
        # Sort by date
        df = df.sort_values('date')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def get_extraction_summary(self) -> Dict[str, Any]:
        """Get summary of extraction process"""
        return self.extraction_stats.copy()
