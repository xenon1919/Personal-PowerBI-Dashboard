"""
Mapping Agent - Handles transaction categorization and mapping
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime
import sys
import os

# Add config directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'config'))
from categories import (
    get_category_hierarchy, 
    get_category_mappings, 
    get_category_by_keywords,
    validate_category_assignment
)

class MappingAgent:
    """Agent responsible for mapping transactions to categories"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.categories = get_category_hierarchy()
        self.mappings = get_category_mappings()
        
    def map_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Map transactions to categories and subcategories
        
        Args:
            df: DataFrame with extracted transaction data
            
        Returns:
            DataFrame with added category columns
        """
        try:
            self.logger.info("Starting transaction mapping")
            
            if df.empty:
                self.logger.warning("No transactions to map")
                return df
            
            # Create a copy to avoid modifying original
            mapped_df = df.copy()
            
            # Add category columns
            mapped_df['category'] = None
            mapped_df['subcategory'] = None
            mapped_df['category_name'] = None
            mapped_df['subcategory_name'] = None
            mapped_df['mapping_confidence'] = 0.0
            mapped_df['mapping_method'] = None
            
            # Map each transaction
            for idx, row in mapped_df.iterrows():
                category_info = self._map_single_transaction(row)
                
                mapped_df.at[idx, 'category'] = category_info['category']
                mapped_df.at[idx, 'subcategory'] = category_info['subcategory']
                mapped_df.at[idx, 'category_name'] = category_info['category_name']
                mapped_df.at[idx, 'subcategory_name'] = category_info['subcategory_name']
                mapped_df.at[idx, 'mapping_confidence'] = category_info['confidence']
                mapped_df.at[idx, 'mapping_method'] = category_info['method']
            
            # Validate mappings
            mapped_df = self._validate_mappings(mapped_df)
            
            # Add mapping metadata
            mapped_df['mapped_at'] = datetime.now()
            mapped_df['mapping_agent'] = 'MappingAgent'
            
            self.logger.info(f"Successfully mapped {len(mapped_df)} transactions")
            
            return mapped_df
            
        except Exception as e:
            self.logger.error(f"Error during transaction mapping: {str(e)}")
            raise
    
    def _map_single_transaction(self, row: pd.Series) -> Dict:
        """
        Map a single transaction to categories
        
        Args:
            row: Transaction row from DataFrame
            
        Returns:
            Dictionary with mapping information
        """
        description = str(row.get('description', '')).lower()
        transaction_type = row.get('transaction_type', '')
        amount = row.get('amount', 0)
        
        # Try exact mapping first
        category_info = self._try_exact_mapping(description)
        if category_info['category']:
            return {
                'category': category_info['category'],
                'subcategory': category_info['subcategory'],
                'category_name': category_info['category_name'],
                'subcategory_name': category_info['subcategory_name'],
                'confidence': 1.0,
                'method': 'exact_mapping'
            }
        
        # Try keyword-based mapping
        category_info = self._try_keyword_mapping(description)
        if category_info['category']:
            return {
                'category': category_info['category'],
                'subcategory': category_info['subcategory'],
                'category_name': category_info['category_name'],
                'subcategory_name': category_info['subcategory_name'],
                'confidence': 0.8,
                'method': 'keyword_mapping'
            }
        
        # Try amount-based mapping for income
        if transaction_type == 'CREDIT' and amount > 1000:
            category_info = self._try_amount_based_mapping(amount, transaction_type)
            if category_info['category']:
                return {
                    'category': category_info['category'],
                    'subcategory': category_info['subcategory'],
                    'category_name': category_info['category_name'],
                    'subcategory_name': category_info['subcategory_name'],
                    'confidence': 0.6,
                    'method': 'amount_based'
                }
        
        # Default mapping based on transaction type
        return self._get_default_mapping(transaction_type)
    
    def _try_exact_mapping(self, description: str) -> Dict:
        """
        Try to find exact mapping for description
        
        Args:
            description: Transaction description
            
        Returns:
            Dictionary with category information
        """
        for mapping, category_path in self.mappings.items():
            if mapping.lower() in description:
                category, subcategory = category_path.split('.')
                category_name = self.categories[category]['name']
                subcategory_name = self.categories[category]['subcategories'][subcategory]['name']
                
                return {
                    'category': category,
                    'subcategory': subcategory,
                    'category_name': category_name,
                    'subcategory_name': subcategory_name
                }
        
        return {'category': None, 'subcategory': None, 'category_name': None, 'subcategory_name': None}
    
    def _try_keyword_mapping(self, description: str) -> Dict:
        """
        Try to find category based on keywords
        
        Args:
            description: Transaction description
            
        Returns:
            Dictionary with category information
        """
        category, subcategory = get_category_by_keywords(description)
        
        if category and subcategory:
            category_name = self.categories[category]['name']
            subcategory_name = self.categories[category]['subcategories'][subcategory]['name']
            
            return {
                'category': category,
                'subcategory': subcategory,
                'category_name': category_name,
                'subcategory_name': subcategory_name
            }
        
        return {'category': None, 'subcategory': None, 'category_name': None, 'subcategory_name': None}
    
    def _try_amount_based_mapping(self, amount: float, transaction_type: str) -> Dict:
        """
        Try to map based on amount patterns
        
        Args:
            amount: Transaction amount
            transaction_type: CR or DR
            
        Returns:
            Dictionary with category information
        """
        if transaction_type == 'CREDIT':
            # Large amounts are likely salary
            if amount > 5000:
                return {
                    'category': 'income',
                    'subcategory': 'salary',
                    'category_name': 'Income',
                    'subcategory_name': 'Salary'
                }
            # Medium amounts might be business income
            elif amount > 500:
                return {
                    'category': 'income',
                    'subcategory': 'business',
                    'category_name': 'Income',
                    'subcategory_name': 'Business Income'
                }
        
        return {'category': None, 'subcategory': None, 'category_name': None, 'subcategory_name': None}
    
    def _get_default_mapping(self, transaction_type: str) -> Dict:
        """
        Get default mapping based on transaction type
        
        Args:
            transaction_type: CR or DR
            
        Returns:
            Dictionary with default category information
        """
        if transaction_type == 'CREDIT':
            return {
                'category': 'income',
                'subcategory': 'transfer_in',
                'category_name': 'Income',
                'subcategory_name': 'Transfers In',
                'confidence': 0.3,
                'method': 'default_income'
            }
        elif transaction_type == 'DEBIT':
            return {
                'category': 'expenses',
                'subcategory': 'transfer_out',
                'category_name': 'Expenses',
                'subcategory_name': 'Transfers Out',
                'confidence': 0.3,
                'method': 'default_expense'
            }
        else:
            return {
                'category': None,
                'subcategory': None,
                'category_name': None,
                'subcategory_name': None,
                'confidence': 0.0,
                'method': 'unknown'
            }
    
    def _validate_mappings(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Validate all mappings for consistency
        
        Args:
            df: DataFrame with mapped transactions
            
        Returns:
            DataFrame with validation results
        """
        # Add validation columns
        df['mapping_valid'] = False
        df['validation_errors'] = ''
        
        for idx, row in df.iterrows():
            is_valid, errors = self._validate_single_mapping(row)
            df.at[idx, 'mapping_valid'] = is_valid
            df.at[idx, 'validation_errors'] = '; '.join(errors) if errors else ''
        
        # Log validation results
        valid_count = df['mapping_valid'].sum()
        total_count = len(df)
        self.logger.info(f"Mapping validation: {valid_count}/{total_count} transactions valid")
        
        return df
    
    def _validate_single_mapping(self, row: pd.Series) -> Tuple[bool, List[str]]:
        """
        Validate a single transaction mapping
        
        Args:
            row: Transaction row
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check if category is assigned
        if not row['category'] or not row['subcategory']:
            errors.append("Missing category or subcategory")
            return False, errors
        
        # Check if category exists in hierarchy
        if row['category'] not in self.categories:
            errors.append(f"Invalid category: {row['category']}")
            return False, errors
        
        if row['subcategory'] not in self.categories[row['category']]['subcategories']:
            errors.append(f"Invalid subcategory: {row['subcategory']}")
            return False, errors
        
        # Check transaction type consistency
        expected_type = self.categories[row['category']]['type']
        actual_type = 'credit' if row['transaction_type'] == 'CREDIT' else 'debit'
        
        if expected_type != actual_type:
            errors.append(f"Type mismatch: expected {expected_type}, got {actual_type}")
        
        # Check amount consistency
        if row['amount'] <= 0:
            errors.append("Invalid amount: must be positive")
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def get_mapping_summary(self, df: pd.DataFrame) -> Dict:
        """
        Get summary of mapping results
        
        Args:
            df: Mapped DataFrame
            
        Returns:
            Summary dictionary
        """
        if df.empty:
            return {
                'total_transactions': 0,
                'mapped_transactions': 0,
                'mapping_accuracy': 0.0,
                'category_distribution': {},
                'validation_summary': {}
            }
        
        # Count mapped transactions
        mapped_count = df['category'].notna().sum()
        total_count = len(df)
        
        # Calculate mapping accuracy
        accuracy = mapped_count / total_count if total_count > 0 else 0.0
        
        # Category distribution
        category_dist = df['category'].value_counts().to_dict()
        
        # Validation summary
        valid_count = df['mapping_valid'].sum()
        validation_summary = {
            'valid': valid_count,
            'invalid': total_count - valid_count,
            'validation_rate': valid_count / total_count if total_count > 0 else 0.0
        }
        
        return {
            'total_transactions': total_count,
            'mapped_transactions': mapped_count,
            'mapping_accuracy': accuracy,
            'category_distribution': category_dist,
            'validation_summary': validation_summary
        }
    
    def suggest_category_improvements(self, df: pd.DataFrame) -> List[Dict]:
        """
        Suggest improvements for category mappings
        
        Args:
            df: Mapped DataFrame
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Find transactions with low confidence
        low_confidence = df[df['mapping_confidence'] < 0.5]
        
        for idx, row in low_confidence.iterrows():
            suggestion = {
                'transaction_id': idx,
                'description': row['description'],
                'current_category': row['category'],
                'current_subcategory': row['subcategory'],
                'confidence': row['mapping_confidence'],
                'suggested_improvements': []
            }
            
            # Suggest based on description patterns
            description = str(row['description']).lower()
            
            # Check for common patterns that might need new mappings
            if 'atm' in description and row['category'] != 'expenses':
                suggestion['suggested_improvements'].append("Consider mapping ATM transactions to Banking Fees")
            
            if 'online' in description and row['category'] != 'expenses':
                suggestion['suggested_improvements'].append("Consider mapping online transactions to Shopping")
            
            if suggestion['suggested_improvements']:
                suggestions.append(suggestion)
        
        return suggestions
