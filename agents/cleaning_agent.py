"""
Cleaning Agent - Handles data validation, cleaning, and quality assurance
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime, timedelta
import re

class CleaningAgent:
    """Agent responsible for data cleaning and validation"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.cleaning_rules = {
            'amount': {
                'min_value': 0.01,
                'max_value': 10000000,
                'allow_negative': False
            },
            'date': {
                'min_date': datetime(2020, 1, 1),
                'max_date': datetime.now() + timedelta(days=1)
            },
            'description': {
                'min_length': 1,
                'max_length': 500,
                'required': True
            }
        }
    
    def clean_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate transaction data
        
        Args:
            df: DataFrame with mapped transactions
            
        Returns:
            Cleaned DataFrame
        """
        try:
            self.logger.info("Starting data cleaning process")
            
            if df.empty:
                self.logger.warning("No data to clean")
                return df
            
            # Create a copy to avoid modifying original
            cleaned_df = df.copy()
            
            # Track cleaning operations
            cleaning_log = []
            
            # 1. Remove duplicates
            initial_count = len(cleaned_df)
            cleaned_df = self._remove_duplicates(cleaned_df)
            duplicates_removed = initial_count - len(cleaned_df)
            if duplicates_removed > 0:
                cleaning_log.append(f"Removed {duplicates_removed} duplicate transactions")
            
            # 2. Clean amounts
            cleaned_df, amount_issues = self._clean_amounts(cleaned_df)
            if amount_issues:
                cleaning_log.extend(amount_issues)
            
            # 3. Clean dates
            cleaned_df, date_issues = self._clean_dates(cleaned_df)
            if date_issues:
                cleaning_log.extend(date_issues)
            
            # 4. Clean descriptions
            cleaned_df, desc_issues = self._clean_descriptions(cleaned_df)
            if desc_issues:
                cleaning_log.extend(desc_issues)
            
            # 5. Validate transaction types
            cleaned_df, type_issues = self._validate_transaction_types(cleaned_df)
            if type_issues:
                cleaning_log.extend(type_issues)
            
            # 6. Check for data consistency
            cleaned_df, consistency_issues = self._check_data_consistency(cleaned_df)
            if consistency_issues:
                cleaning_log.extend(consistency_issues)
            
            # 7. Add cleaning metadata
            cleaned_df = self._add_cleaning_metadata(cleaned_df, cleaning_log)
            
            self.logger.info(f"Data cleaning completed. {len(cleaning_log)} issues addressed")
            
            return cleaned_df
            
        except Exception as e:
            self.logger.error(f"Error during data cleaning: {str(e)}")
            raise
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate transactions
        
        Args:
            df: DataFrame to clean
            
        Returns:
            DataFrame with duplicates removed
        """
        # Check for exact duplicates
        initial_count = len(df)
        
        # Remove exact duplicates based on key fields
        df = df.drop_duplicates(subset=['date', 'description', 'amount', 'transaction_type'], keep='first')
        
        # Check for near-duplicates (same date, amount, type but slightly different descriptions)
        df = self._remove_near_duplicates(df)
        
        duplicates_removed = initial_count - len(df)
        if duplicates_removed > 0:
            self.logger.info(f"Removed {duplicates_removed} duplicate transactions")
        
        return df
    
    def _remove_near_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove near-duplicate transactions
        
        Args:
            df: DataFrame to clean
            
        Returns:
            DataFrame with near-duplicates removed
        """
        # Group by date, amount, and type
        grouped = df.groupby(['date', 'amount', 'transaction_type'])
        
        cleaned_transactions = []
        
        for (date, amount, trans_type), group in grouped:
            if len(group) == 1:
                cleaned_transactions.append(group.iloc[0])
            else:
                # Multiple transactions with same date, amount, type
                # Keep the one with the most complete description
                best_transaction = group.loc[group['description'].str.len().idxmax()]
                cleaned_transactions.append(best_transaction)
        
        return pd.DataFrame(cleaned_transactions)
    
    def _clean_amounts(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Clean and validate amount data
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Tuple of (cleaned_df, list_of_issues)
        """
        issues = []
        
        # Check for invalid amounts
        invalid_amounts = df[
            (df['amount'] < self.cleaning_rules['amount']['min_value']) |
            (df['amount'] > self.cleaning_rules['amount']['max_value'])
        ]
        
        if not invalid_amounts.empty:
            issues.append(f"Found {len(invalid_amounts)} transactions with invalid amounts")
            # Remove invalid amounts
            df = df[~df.index.isin(invalid_amounts.index)]
        
        # Check for zero amounts
        zero_amounts = df[df['amount'] == 0]
        if not zero_amounts.empty:
            issues.append(f"Found {len(zero_amounts)} transactions with zero amounts")
            # Remove zero amounts
            df = df[~df.index.isin(zero_amounts.index)]
        
        # Round amounts to 2 decimal places
        df['amount'] = df['amount'].round(2)
        
        return df, issues
    
    def _clean_dates(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Clean and validate date data
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Tuple of (cleaned_df, list_of_issues)
        """
        issues = []
        
        # Check for invalid dates
        invalid_dates = df[
            (df['date'] < self.cleaning_rules['date']['min_date']) |
            (df['date'] > self.cleaning_rules['date']['max_date'])
        ]
        
        if not invalid_dates.empty:
            issues.append(f"Found {len(invalid_dates)} transactions with invalid dates")
            # Remove invalid dates
            df = df[~df.index.isin(invalid_dates.index)]
        
        # Check for future dates
        future_dates = df[df['date'] > datetime.now()]
        if not future_dates.empty:
            issues.append(f"Found {len(future_dates)} transactions with future dates")
            # Remove future dates
            df = df[~df.index.isin(future_dates.index)]
        
        # Ensure dates are in datetime format
        df['date'] = pd.to_datetime(df['date'])
        
        # Sort by date
        df = df.sort_values('date')
        
        return df, issues
    
    def _clean_descriptions(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Clean and validate description data
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Tuple of (cleaned_df, list_of_issues)
        """
        issues = []
        
        # Check for missing descriptions
        missing_descriptions = df[df['description'].isna() | (df['description'] == '')]
        if not missing_descriptions.empty:
            issues.append(f"Found {len(missing_descriptions)} transactions with missing descriptions")
            # Fill missing descriptions with placeholder
            df.loc[missing_descriptions.index, 'description'] = 'Unknown Transaction'
        
        # Clean description text
        df['description'] = df['description'].astype(str).str.strip()
        
        # Remove extra whitespace
        df['description'] = df['description'].str.replace(r'\s+', ' ', regex=True)
        
        # Check description length
        long_descriptions = df[df['description'].str.len() > self.cleaning_rules['description']['max_length']]
        if not long_descriptions.empty:
            issues.append(f"Found {len(long_descriptions)} transactions with very long descriptions")
            # Truncate long descriptions
            df.loc[long_descriptions.index, 'description'] = df.loc[long_descriptions.index, 'description'].str[:self.cleaning_rules['description']['max_length']] + '...'
        
        return df, issues
    
    def _validate_transaction_types(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Validate transaction types
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Tuple of (cleaned_df, list_of_issues)
        """
        issues = []
        
        # Check for invalid transaction types
        invalid_types = df[~df['transaction_type'].isin(['CREDIT', 'DEBIT'])]
        if not invalid_types.empty:
            issues.append(f"Found {len(invalid_types)} transactions with invalid types")
            # Remove invalid types
            df = df[~df.index.isin(invalid_types.index)]
        
        # Check for consistency between type and amount
        # CREDIT transactions should have positive amounts
        cr_negative = df[(df['transaction_type'] == 'CREDIT') & (df['amount'] < 0)]
        if not cr_negative.empty:
            issues.append(f"Found {len(cr_negative)} CREDIT transactions with negative amounts")
            # Fix by making amounts positive
            df.loc[cr_negative.index, 'amount'] = df.loc[cr_negative.index, 'amount'].abs()
        
        # DEBIT transactions should have positive amounts
        dr_negative = df[(df['transaction_type'] == 'DEBIT') & (df['amount'] < 0)]
        if not dr_negative.empty:
            issues.append(f"Found {len(dr_negative)} DEBIT transactions with negative amounts")
            # Fix by making amounts positive
            df.loc[dr_negative.index, 'amount'] = df.loc[dr_negative.index, 'amount'].abs()
        
        return df, issues
    
    def _check_data_consistency(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Check for data consistency issues
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Tuple of (cleaned_df, list_of_issues)
        """
        issues = []
        
        # Check for balance consistency if balance column exists
        if 'balance' in df.columns:
            # Sort by date to check balance progression
            df_sorted = df.sort_values('date').copy()
            
            # Calculate expected balance changes
            df_sorted['expected_balance_change'] = df_sorted.apply(
                lambda row: row['amount'] if row['transaction_type'] == 'CREDIT' else -row['amount'], axis=1
            )
            
            # Check for large balance discrepancies
            if 'balance' in df_sorted.columns and not df_sorted['balance'].isna().all():
                # Find transactions where balance doesn't match expected
                balance_issues = []
                for idx, row in df_sorted.iterrows():
                    if pd.notna(row['balance']):
                        # This is a simplified check - in practice you'd need more sophisticated logic
                        pass
                
                if balance_issues:
                    issues.append(f"Found {len(balance_issues)} potential balance inconsistencies")
        
        # Check for unusual transaction patterns
        # Large amounts that might be errors
        large_amounts = df[df['amount'] > 100000]
        if not large_amounts.empty:
            issues.append(f"Found {len(large_amounts)} transactions with unusually large amounts (>100k)")
        
        # Check for rapid successive transactions (potential duplicates)
        if len(df) > 1:
            df_sorted = df.sort_values('date')
            time_diff = df_sorted['date'].diff()
            rapid_transactions = time_diff[time_diff < timedelta(minutes=1)]
            if len(rapid_transactions) > 0:
                issues.append(f"Found {len(rapid_transactions)} transactions within 1 minute of each other")
        
        return df, issues
    
    def _add_cleaning_metadata(self, df: pd.DataFrame, cleaning_log: List[str]) -> pd.DataFrame:
        """
        Add cleaning metadata to DataFrame
        
        Args:
            df: DataFrame to update
            cleaning_log: List of cleaning operations performed
            
        Returns:
            DataFrame with cleaning metadata
        """
        df['cleaned_at'] = datetime.now()
        df['cleaning_agent'] = 'CleaningAgent'
        df['cleaning_notes'] = '; '.join(cleaning_log) if cleaning_log else 'No issues found'
        
        return df
    
    def get_cleaning_summary(self, df: pd.DataFrame) -> Dict:
        """
        Get summary of cleaning results
        
        Args:
            df: Cleaned DataFrame
            
        Returns:
            Summary dictionary
        """
        if df.empty:
            return {
                'total_transactions': 0,
                'cleaned_transactions': 0,
                'issues_found': 0,
                'cleaning_quality_score': 0.0
            }
        
        # Calculate cleaning quality score
        total_issues = 0
        if 'cleaning_notes' in df.columns:
            total_issues = df['cleaning_notes'].str.count('Found').sum()
        
        # Quality score based on data completeness and consistency
        completeness_score = 1.0 - (df.isnull().sum().sum() / (len(df) * len(df.columns)))
        consistency_score = 1.0 - (total_issues / len(df)) if len(df) > 0 else 1.0
        
        quality_score = (completeness_score + consistency_score) / 2
        
        return {
            'total_transactions': len(df),
            'cleaned_transactions': len(df),
            'issues_found': total_issues,
            'cleaning_quality_score': round(quality_score, 3),
            'completeness_score': round(completeness_score, 3),
            'consistency_score': round(consistency_score, 3)
        }
    
    def generate_data_quality_report(self, df: pd.DataFrame) -> Dict:
        """
        Generate comprehensive data quality report
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Data quality report
        """
        if df.empty:
            return {'error': 'No data to analyze'}
        
        report = {
            'summary': self.get_cleaning_summary(df),
            'column_analysis': {},
            'data_patterns': {},
            'recommendations': []
        }
        
        # Analyze each column
        for column in df.columns:
            if column in ['date', 'amount', 'transaction_type', 'description', 'category', 'subcategory']:
                col_analysis = self._analyze_column(df[column], column)
                report['column_analysis'][column] = col_analysis
        
        # Analyze data patterns
        report['data_patterns'] = {
            'date_range': {
                'start': df['date'].min().strftime('%Y-%m-%d'),
                'end': df['date'].max().strftime('%Y-%m-%d'),
                'total_days': (df['date'].max() - df['date'].min()).days
            },
            'amount_distribution': {
                'mean': df['amount'].mean(),
                'median': df['amount'].median(),
                'std': df['amount'].std(),
                'min': df['amount'].min(),
                'max': df['amount'].max()
            },
            'transaction_type_distribution': df['transaction_type'].value_counts().to_dict()
        }
        
        # Generate recommendations
        report['recommendations'] = self._generate_recommendations(df)
        
        return report
    
    def _analyze_column(self, series: pd.Series, column_name: str) -> Dict:
        """
        Analyze a single column for data quality
        
        Args:
            series: Column data
            column_name: Name of the column
            
        Returns:
            Column analysis dictionary
        """
        analysis = {
            'total_values': len(series),
            'null_count': series.isnull().sum(),
            'null_percentage': (series.isnull().sum() / len(series)) * 100,
            'unique_values': series.nunique(),
            'data_type': str(series.dtype)
        }
        
        if column_name == 'amount':
            analysis.update({
                'min_value': series.min(),
                'max_value': series.max(),
                'mean_value': series.mean(),
                'zero_count': (series == 0).sum()
            })
        elif column_name == 'date':
            analysis.update({
                'min_date': series.min(),
                'max_date': series.max(),
                'date_range_days': (series.max() - series.min()).days
            })
        
        return analysis
    
    def _generate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """
        Generate data quality recommendations
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Check for missing categories
        missing_categories = df[df['category'].isna()]
        if len(missing_categories) > 0:
            recommendations.append(f"Review {len(missing_categories)} transactions with missing categories")
        
        # Check for low confidence mappings
        if 'mapping_confidence' in df.columns:
            low_confidence = df[df['mapping_confidence'] < 0.5]
            if len(low_confidence) > 0:
                recommendations.append(f"Review {len(low_confidence)} transactions with low mapping confidence")
        
        # Check for unusual amounts
        amount_mean = df['amount'].mean()
        amount_std = df['amount'].std()
        unusual_amounts = df[df['amount'] > amount_mean + (3 * amount_std)]
        if len(unusual_amounts) > 0:
            recommendations.append(f"Review {len(unusual_amounts)} transactions with unusually high amounts")
        
        # Check for data gaps
        if len(df) > 1:
            df_sorted = df.sort_values('date')
            date_gaps = df_sorted['date'].diff()
            large_gaps = date_gaps[date_gaps > timedelta(days=7)]
            if len(large_gaps) > 0:
                recommendations.append(f"Found {len(large_gaps)} gaps of more than 7 days in transaction data")
        
        return recommendations
