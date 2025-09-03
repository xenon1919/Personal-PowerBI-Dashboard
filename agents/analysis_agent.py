"""
Analysis Agent - Generates financial insights and metrics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime, timedelta
import calendar

class AnalysisAgent:
    """Agent responsible for financial analysis and insights generation"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def analyze_finances(self, df: pd.DataFrame) -> Dict:
        """
        Perform comprehensive financial analysis
        
        Args:
            df: Cleaned and mapped transaction DataFrame
            
        Returns:
            Dictionary with all analysis results
        """
        try:
            self.logger.info("Starting financial analysis")
            
            if df.empty:
                self.logger.warning("No data to analyze")
                return {'error': 'No data available for analysis'}
            
            analysis_results = {
                'summary': self._generate_summary_metrics(df),
                'income_analysis': self._analyze_income(df),
                'expense_analysis': self._analyze_expenses(df),
                'trends': self._analyze_trends(df),
                'category_breakdown': self._analyze_categories(df),
                'monthly_analysis': self._analyze_monthly_patterns(df),
                'insights': self._generate_insights(df),
                'recommendations': self._generate_recommendations(df)
            }
            
            self.logger.info("Financial analysis completed successfully")
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"Error during financial analysis: {str(e)}")
            raise
    
    def _generate_summary_metrics(self, df: pd.DataFrame) -> Dict:
        """
        Generate summary financial metrics
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            Summary metrics dictionary
        """
        # Separate income and expenses
        income_df = df[df['transaction_type'] == 'CREDIT']
        expense_df = df[df['transaction_type'] == 'DEBIT']
        
        # Calculate totals
        total_income = income_df['amount'].sum()
        total_expenses = expense_df['amount'].sum()
        net_income = total_income - total_expenses
        
        # Calculate averages
        avg_income = income_df['amount'].mean() if len(income_df) > 0 else 0
        avg_expense = expense_df['amount'].mean() if len(expense_df) > 0 else 0
        
        # Calculate savings rate
        savings_rate = (net_income / total_income * 100) if total_income > 0 else 0
        
        # Date range
        date_range = (df['date'].max() - df['date'].min()).days
        
        return {
            'total_income': round(total_income, 2),
            'total_expenses': round(total_expenses, 2),
            'net_income': round(net_income, 2),
            'avg_income': round(avg_income, 2),
            'avg_expense': round(avg_expense, 2),
            'savings_rate': round(savings_rate, 2),
            'total_transactions': len(df),
            'income_transactions': len(income_df),
            'expense_transactions': len(expense_df),
            'date_range_days': date_range,
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _analyze_income(self, df: pd.DataFrame) -> Dict:
        """
        Analyze income patterns
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            Income analysis dictionary
        """
        income_df = df[df['transaction_type'] == 'CREDIT'].copy()
        
        if income_df.empty:
            return {'error': 'No income transactions found'}
        
        # Income by category
        income_by_category = {}
        if 'category' in income_df.columns:
            income_by_category = income_df.groupby('category')['amount'].agg(['sum', 'count', 'mean']).round(2).to_dict('index')
        
        # Income by subcategory
        income_by_subcategory = {}
        if 'subcategory' in income_df.columns:
            income_by_subcategory = income_df.groupby('subcategory')['amount'].agg(['sum', 'count', 'mean']).round(2).to_dict('index')
        
        # Income trends over time
        income_df['month'] = income_df['date'].dt.to_period('M')
        monthly_income = income_df.groupby('month')['amount'].sum().round(2)
        monthly_income = {str(k): v for k, v in monthly_income.to_dict().items()}
        
        # Largest income sources
        top_income_sources = income_df.nlargest(5, 'amount')[['date', 'description', 'amount', 'category', 'subcategory']].to_dict('records')
        
        return {
            'total_income': round(income_df['amount'].sum(), 2),
            'income_transactions': len(income_df),
            'avg_income_per_transaction': round(income_df['amount'].mean(), 2),
            'income_by_category': income_by_category,
            'income_by_subcategory': income_by_subcategory,
            'monthly_income': monthly_income,
            'top_income_sources': top_income_sources,
            'income_distribution': {
                'min': round(income_df['amount'].min(), 2),
                'max': round(income_df['amount'].max(), 2),
                'median': round(income_df['amount'].median(), 2),
                'std': round(income_df['amount'].std(), 2)
            }
        }
    
    def _analyze_expenses(self, df: pd.DataFrame) -> Dict:
        """
        Analyze expense patterns
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            Expense analysis dictionary
        """
        expense_df = df[df['transaction_type'] == 'DEBIT'].copy()
        
        if expense_df.empty:
            return {'error': 'No expense transactions found'}
        
        # Expenses by category
        expenses_by_category = {}
        if 'category' in expense_df.columns:
            expenses_by_category = expense_df.groupby('category')['amount'].agg(['sum', 'count', 'mean']).round(2).to_dict('index')
        
        # Expenses by subcategory
        expenses_by_subcategory = {}
        if 'subcategory' in expense_df.columns:
            expenses_by_subcategory = expense_df.groupby('subcategory')['amount'].agg(['sum', 'count', 'mean']).round(2).to_dict('index')
        
        # Expense trends over time
        expense_df['month'] = expense_df['date'].dt.to_period('M')
        monthly_expenses = expense_df.groupby('month')['amount'].sum().round(2)
        monthly_expenses = {str(k): v for k, v in monthly_expenses.to_dict().items()}
        
        # Largest expenses
        top_expenses = expense_df.nlargest(10, 'amount')[['date', 'description', 'amount', 'category', 'subcategory']].to_dict('records')
        
        # Daily average expenses
        expense_df['day'] = expense_df['date'].dt.date
        daily_expenses = expense_df.groupby('day')['amount'].sum()
        avg_daily_expense = daily_expenses.mean()
        
        return {
            'total_expenses': round(expense_df['amount'].sum(), 2),
            'expense_transactions': len(expense_df),
            'avg_expense_per_transaction': round(expense_df['amount'].mean(), 2),
            'avg_daily_expense': round(avg_daily_expense, 2),
            'expenses_by_category': expenses_by_category,
            'expenses_by_subcategory': expenses_by_subcategory,
            'monthly_expenses': monthly_expenses,
            'top_expenses': top_expenses,
            'expense_distribution': {
                'min': round(expense_df['amount'].min(), 2),
                'max': round(expense_df['amount'].max(), 2),
                'median': round(expense_df['amount'].median(), 2),
                'std': round(expense_df['amount'].std(), 2)
            }
        }
    
    def _analyze_trends(self, df: pd.DataFrame) -> Dict:
        """
        Analyze financial trends over time
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            Trends analysis dictionary
        """
        # Add time-based columns
        df_copy = df.copy()
        df_copy['month'] = df_copy['date'].dt.to_period('M')
        df_copy['week'] = df_copy['date'].dt.to_period('W')
        df_copy['day_of_week'] = df_copy['date'].dt.day_name()
        
        # Monthly trends
        monthly_trends = df_copy.groupby('month').agg({
            'amount': 'sum',
            'transaction_type': lambda x: (x == 'CREDIT').sum() - (x == 'DEBIT').sum()  # Net transactions
        }).round(2)
        
        # Weekly trends
        weekly_trends = df_copy.groupby('week').agg({
            'amount': 'sum',
            'transaction_type': lambda x: (x == 'CREDIT').sum() - (x == 'DEBIT').sum()
        }).round(2)
        
        # Day of week patterns
        day_of_week_patterns = df_copy.groupby('day_of_week').agg({
            'amount': 'sum',
            'transaction_type': 'count'
        }).round(2)
        
        # Growth rates
        monthly_income = df_copy[df_copy['transaction_type'] == 'CREDIT'].groupby('month')['amount'].sum()
        monthly_expenses = df_copy[df_copy['transaction_type'] == 'DEBIT'].groupby('month')['amount'].sum()
        
        income_growth = self._calculate_growth_rate(monthly_income)
        expense_growth = self._calculate_growth_rate(monthly_expenses)
        
        return {
            'monthly_trends': {str(k): v for k, v in monthly_trends.to_dict('index').items()},
            'weekly_trends': {str(k): v for k, v in weekly_trends.to_dict('index').items()},
            'day_of_week_patterns': day_of_week_patterns.to_dict('index'),
            'income_growth_rate': round(income_growth, 2),
            'expense_growth_rate': round(expense_growth, 2),
            'trend_analysis': self._interpret_trends(monthly_income, monthly_expenses)
        }
    
    def _analyze_categories(self, df: pd.DataFrame) -> Dict:
        """
        Analyze spending by categories
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            Category analysis dictionary
        """
        if 'category' not in df.columns or 'subcategory' not in df.columns:
            return {'error': 'Category information not available'}
        
        # Category breakdown
        category_breakdown = df.groupby('category').agg({
            'amount': 'sum',
            'transaction_type': 'count'
        }).round(2)
        
        # Subcategory breakdown
        subcategory_breakdown = df.groupby(['category', 'subcategory']).agg({
            'amount': 'sum',
            'transaction_type': 'count'
        }).round(2)
        
        # Top spending categories
        top_categories = category_breakdown.nlargest(5, 'amount')
        
        # Category efficiency (spending vs. frequency)
        category_efficiency = df.groupby('category').agg({
            'amount': ['sum', 'mean', 'count']
        }).round(2)
        category_efficiency.columns = ['total_amount', 'avg_amount', 'transaction_count']
        
        return {
            'category_breakdown': category_breakdown.to_dict('index'),
            'subcategory_breakdown': subcategory_breakdown.to_dict('index'),
            'top_categories': top_categories.to_dict('index'),
            'category_efficiency': category_efficiency.to_dict('index')
        }
    
    def _analyze_monthly_patterns(self, df: pd.DataFrame) -> Dict:
        """
        Analyze monthly spending and income patterns
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            Monthly analysis dictionary
        """
        df_copy = df.copy()
        df_copy['month'] = df_copy['date'].dt.to_period('M')
        df_copy['month_name'] = df_copy['date'].dt.strftime('%B %Y')
        
        # Monthly income vs expenses
        monthly_income = df_copy[df_copy['transaction_type'] == 'CREDIT'].groupby('month')['amount'].sum()
        monthly_expenses = df_copy[df_copy['transaction_type'] == 'DEBIT'].groupby('month')['amount'].sum()
        
        # Calculate monthly net income
        monthly_net = monthly_income.sub(monthly_expenses, fill_value=0)
        
        # Monthly savings rate
        monthly_savings_rate = (monthly_net / monthly_income * 100).fillna(0)
        
        # Seasonal patterns
        df_copy['season'] = df_copy['date'].dt.month.map(self._get_season)
        seasonal_patterns = df_copy.groupby('season')['amount'].sum()
        
        return {
            'monthly_income': {str(k): v for k, v in monthly_income.to_dict().items()},
            'monthly_expenses': {str(k): v for k, v in monthly_expenses.to_dict().items()},
            'monthly_net_income': {str(k): v for k, v in monthly_net.to_dict().items()},
            'monthly_savings_rate': {str(k): v for k, v in monthly_savings_rate.round(2).to_dict().items()},
            'seasonal_patterns': seasonal_patterns.to_dict(),
            'best_month': monthly_net.idxmax().strftime('%B %Y') if not monthly_net.empty else None,
            'worst_month': monthly_net.idxmin().strftime('%B %Y') if not monthly_net.empty else None
        }
    
    def _generate_insights(self, df: pd.DataFrame) -> List[Dict]:
        """
        Generate actionable financial insights
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            List of insights
        """
        insights = []
        
        # Analyze spending patterns
        expense_df = df[df['transaction_type'] == 'DEBIT']
        if not expense_df.empty:
            # High spending days
            expense_df['day_of_week'] = expense_df['date'].dt.day_name()
            day_spending = expense_df.groupby('day_of_week')['amount'].sum()
            highest_spending_day = day_spending.idxmax()
            insights.append({
                'type': 'spending_pattern',
                'title': 'Highest Spending Day',
                'description': f'You spend the most on {highest_spending_day}s',
                'value': f'₹{day_spending[highest_spending_day]:,.2f}',
                'recommendation': f'Consider reviewing your {highest_spending_day} spending habits'
            })
            
            # Large transactions
            large_transactions = expense_df[expense_df['amount'] > expense_df['amount'].quantile(0.95)]
            if len(large_transactions) > 0:
                insights.append({
                    'type': 'large_transactions',
                    'title': 'Large Transactions',
                    'description': f'You have {len(large_transactions)} transactions in the top 5% by amount',
                    'value': f'₹{large_transactions["amount"].sum():,.2f}',
                    'recommendation': 'Review these large expenses to identify potential savings opportunities'
                })
        
        # Analyze income patterns
        income_df = df[df['transaction_type'] == 'CREDIT']
        if not income_df.empty:
            # Income consistency
            income_df['month'] = income_df['date'].dt.to_period('M')
            monthly_income = income_df.groupby('month')['amount'].sum()
            income_volatility = monthly_income.std() / monthly_income.mean() if monthly_income.mean() > 0 else 0
            
            if income_volatility > 0.5:
                insights.append({
                    'type': 'income_volatility',
                    'title': 'Income Volatility',
                    'description': 'Your monthly income varies significantly',
                    'value': f'{income_volatility:.1%}',
                    'recommendation': 'Consider building an emergency fund to handle income fluctuations'
                })
        
        # Savings insights
        total_income = income_df['amount'].sum()
        total_expenses = expense_df['amount'].sum()
        savings_rate = (total_income - total_expenses) / total_income if total_income > 0 else 0
        
        if savings_rate < 0.2:
            insights.append({
                'type': 'savings_rate',
                'title': 'Low Savings Rate',
                'description': f'Your savings rate is {savings_rate:.1%}',
                'value': f'{savings_rate:.1%}',
                'recommendation': 'Aim to save at least 20% of your income. Review your expenses to identify areas to cut back.'
            })
        
        return insights
    
    def _generate_recommendations(self, df: pd.DataFrame) -> List[Dict]:
        """
        Generate financial recommendations
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Analyze spending categories
        if 'category' in df.columns and 'subcategory' in df.columns:
            expense_df = df[df['transaction_type'] == 'DEBIT']
            if not expense_df.empty:
                # Find highest spending category
                category_spending = expense_df.groupby('category')['amount'].sum()
                top_category = category_spending.idxmax()
                top_amount = category_spending.max()
                
                recommendations.append({
                    'priority': 'high',
                    'category': 'spending_optimization',
                    'title': f'Review {top_category.title()} Spending',
                    'description': f'Your {top_category} expenses are ₹{top_amount:,.2f}',
                    'action': f'Analyze your {top_category} spending and identify areas to reduce costs'
                })
                
                # Check for frequent small expenses
                small_expenses = expense_df[expense_df['amount'] < expense_df['amount'].quantile(0.25)]
                if len(small_expenses) > len(expense_df) * 0.5:
                    recommendations.append({
                        'priority': 'medium',
                        'category': 'expense_tracking',
                        'title': 'Track Small Expenses',
                        'description': f'You have {len(small_expenses)} small transactions',
                        'action': 'Small expenses can add up quickly. Track them to identify patterns.'
                    })
        
        # Income optimization
        income_df = df[df['transaction_type'] == 'CREDIT']
        if not income_df.empty:
            # Check for income diversification
            income_sources = income_df['subcategory'].nunique() if 'subcategory' in income_df.columns else 1
            if income_sources < 2:
                recommendations.append({
                    'priority': 'medium',
                    'category': 'income_diversification',
                    'title': 'Diversify Income Sources',
                    'description': 'You have limited income sources',
                    'action': 'Consider developing additional income streams for financial security'
                })
        
        return recommendations
    
    def _calculate_growth_rate(self, series: pd.Series) -> float:
        """
        Calculate growth rate for a time series
        
        Args:
            series: Time series data
            
        Returns:
            Growth rate percentage
        """
        if len(series) < 2:
            return 0.0
        
        first_value = series.iloc[0]
        last_value = series.iloc[-1]
        
        if first_value == 0:
            return 0.0
        
        growth_rate = ((last_value - first_value) / first_value) * 100
        return growth_rate
    
    def _interpret_trends(self, income_series: pd.Series, expense_series: pd.Series) -> str:
        """
        Interpret financial trends
        
        Args:
            income_series: Monthly income data
            expense_series: Monthly expense data
            
        Returns:
            Trend interpretation string
        """
        if income_series.empty or expense_series.empty:
            return "Insufficient data for trend analysis"
        
        income_trend = self._calculate_growth_rate(income_series)
        expense_trend = self._calculate_growth_rate(expense_series)
        
        if income_trend > expense_trend and income_trend > 0:
            return "Positive trend: Income growing faster than expenses"
        elif expense_trend > income_trend and expense_trend > 0:
            return "Concerning trend: Expenses growing faster than income"
        elif income_trend < 0 and expense_trend < 0:
            return "Declining trend: Both income and expenses decreasing"
        else:
            return "Stable trend: Income and expenses growing at similar rates"
    
    def _get_season(self, month: int) -> str:
        """
        Get season for a given month
        
        Args:
            month: Month number (1-12)
            
        Returns:
            Season name
        """
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Fall'
    
    def export_analysis(self, analysis_results: Dict, format: str = 'json') -> str:
        """
        Export analysis results
        
        Args:
            analysis_results: Analysis results dictionary
            format: Export format ('json', 'csv', 'excel')
            
        Returns:
            Export file path or data
        """
        if format == 'json':
            return analysis_results
        elif format == 'csv':
            # Convert relevant parts to CSV
            summary_df = pd.DataFrame([analysis_results['summary']])
            return summary_df.to_csv(index=False)
        else:
            return "Unsupported export format"
