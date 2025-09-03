"""
Transaction Categories Configuration
Ensures accurate categorization and prevents incorrect aggregation
"""

# Main transaction categories
TRANSACTION_CATEGORIES = {
    'income': {
        'name': 'Income',
        'description': 'Money received into account',
        'type': 'credit',
        'subcategories': {
            'salary': {
                'name': 'Salary',
                'keywords': ['salary', 'payroll', 'wages', 'income', 'credit'],
                'description': 'Regular employment income'
            },
            'business': {
                'name': 'Business Income',
                'keywords': ['business', 'consulting', 'freelance', 'client'],
                'description': 'Business or consulting income'
            },
            'investment': {
                'name': 'Investment Returns',
                'keywords': ['dividend', 'interest', 'investment', 'return', 'profit'],
                'description': 'Investment income and returns'
            },
            'refund': {
                'name': 'Refunds',
                'keywords': ['refund', 'return', 'cashback', 'rebate'],
                'description': 'Money returned or refunded'
            },
            'transfer_in': {
                'name': 'Transfers In',
                'keywords': ['transfer', 'from', 'credit', 'deposit'],
                'description': 'Money transferred from other accounts'
            }
        }
    },
    
    'expenses': {
        'name': 'Expenses',
        'description': 'Money spent from account',
        'type': 'debit',
        'subcategories': {
            'food_dining': {
                'name': 'Food & Dining',
                'keywords': ['restaurant', 'food', 'dining', 'cafe', 'meal', 'grocery', 'supermarket'],
                'description': 'Food and dining expenses'
            },
            'transportation': {
                'name': 'Transportation',
                'keywords': ['uber', 'lyft', 'taxi', 'fuel', 'gas', 'parking', 'toll', 'metro', 'bus'],
                'description': 'Transportation and travel expenses'
            },
            'shopping': {
                'name': 'Shopping',
                'keywords': ['amazon', 'walmart', 'target', 'mall', 'store', 'shop', 'purchase'],
                'description': 'General shopping and retail'
            },
            'entertainment': {
                'name': 'Entertainment',
                'keywords': ['netflix', 'spotify', 'movie', 'theater', 'concert', 'game', 'entertainment'],
                'description': 'Entertainment and recreation'
            },
            'utilities': {
                'name': 'Utilities',
                'keywords': ['electricity', 'water', 'gas', 'internet', 'phone', 'utility', 'bill'],
                'description': 'Utility bills and services'
            },
            'healthcare': {
                'name': 'Healthcare',
                'keywords': ['medical', 'doctor', 'hospital', 'pharmacy', 'health', 'dental'],
                'description': 'Healthcare and medical expenses'
            },
            'education': {
                'name': 'Education',
                'keywords': ['school', 'college', 'university', 'course', 'training', 'education'],
                'description': 'Education and training expenses'
            },
            'housing': {
                'name': 'Housing',
                'keywords': ['rent', 'mortgage', 'home', 'house', 'apartment', 'maintenance'],
                'description': 'Housing related expenses'
            },
            'insurance': {
                'name': 'Insurance',
                'keywords': ['insurance', 'premium', 'policy', 'coverage'],
                'description': 'Insurance premiums and payments'
            },
            'banking': {
                'name': 'Banking Fees',
                'keywords': ['fee', 'charge', 'atm', 'service', 'maintenance'],
                'description': 'Banking fees and charges'
            },
            'transfer_out': {
                'name': 'Transfers Out',
                'keywords': ['transfer', 'to', 'debit', 'withdrawal'],
                'description': 'Money transferred to other accounts'
            }
        }
    }
}

# Category mapping rules for specific transaction descriptions
CATEGORY_MAPPINGS = {
    # Income mappings
    'salary credit': 'income.salary',
    'payroll': 'income.salary',
    'wages': 'income.salary',
    'business income': 'income.business',
    'consulting fee': 'income.business',
    'dividend': 'income.investment',
    'interest credit': 'income.investment',
    'refund': 'income.refund',
    'cashback': 'income.refund',
    
    # Expense mappings
    'restaurant': 'expenses.food_dining',
    'food': 'expenses.food_dining',
    'grocery': 'expenses.food_dining',
    'uber': 'expenses.transportation',
    'lyft': 'expenses.transportation',
    'taxi': 'expenses.transportation',
    'fuel': 'expenses.transportation',
    'parking': 'expenses.transportation',
    'amazon': 'expenses.shopping',
    'walmart': 'expenses.shopping',
    'target': 'expenses.shopping',
    'netflix': 'expenses.entertainment',
    'spotify': 'expenses.entertainment',
    'movie': 'expenses.entertainment',
    'electricity': 'expenses.utilities',
    'water bill': 'expenses.utilities',
    'internet': 'expenses.utilities',
    'phone bill': 'expenses.utilities',
    'medical': 'expenses.healthcare',
    'doctor': 'expenses.healthcare',
    'pharmacy': 'expenses.healthcare',
    'school': 'expenses.education',
    'college': 'expenses.education',
    'course': 'expenses.education',
    'rent': 'expenses.housing',
    'mortgage': 'expenses.housing',
    'insurance': 'expenses.insurance',
    'premium': 'expenses.insurance',
    'bank fee': 'expenses.banking',
    'atm fee': 'expenses.banking',
    'service charge': 'expenses.banking'
}

# Category validation rules
CATEGORY_VALIDATION_RULES = {
    'income': {
        'allowed_types': ['CREDIT'],
        'amount_validation': 'positive',
        'description_required': True
    },
    'expenses': {
        'allowed_types': ['DEBIT'],
        'amount_validation': 'positive',
        'description_required': True
    }
}

# Subcategory validation rules
SUBCATEGORY_VALIDATION_RULES = {
    'income.salary': {
        'frequency': 'monthly',
        'amount_range': (1000, 1000000),
        'description_patterns': ['salary', 'payroll', 'wages']
    },
    'income.business': {
        'frequency': 'variable',
        'amount_range': (100, 1000000),
        'description_patterns': ['business', 'consulting', 'client']
    },
    'expenses.food_dining': {
        'frequency': 'daily',
        'amount_range': (1, 10000),
        'description_patterns': ['restaurant', 'food', 'grocery']
    },
    'expenses.transportation': {
        'frequency': 'daily',
        'amount_range': (1, 5000),
        'description_patterns': ['uber', 'lyft', 'taxi', 'fuel']
    }
}

def get_category_hierarchy():
    """Get the complete category hierarchy"""
    return TRANSACTION_CATEGORIES

def get_category_mappings():
    """Get category mapping rules"""
    return CATEGORY_MAPPINGS

def get_validation_rules():
    """Get validation rules for categories"""
    return CATEGORY_VALIDATION_RULES

def get_subcategory_validation_rules():
    """Get validation rules for subcategories"""
    return SUBCATEGORY_VALIDATION_RULES

def validate_category_assignment(transaction_type: str, category: str, subcategory: str) -> bool:
    """
    Validate if a category assignment is correct
    
    Args:
        transaction_type: CREDIT or DEBIT
        category: Main category
        subcategory: Subcategory
        
    Returns:
        True if valid, False otherwise
    """
    if category not in CATEGORY_VALIDATION_RULES:
        return False
    
    rule = CATEGORY_VALIDATION_RULES[category]
    
    # Check transaction type
    if transaction_type not in rule['allowed_types']:
        return False
    
    # Check if subcategory exists
    if category not in TRANSACTION_CATEGORIES:
        return False
    
    if subcategory not in TRANSACTION_CATEGORIES[category]['subcategories']:
        return False
    
    return True

def get_category_by_keywords(description: str) -> tuple:
    """
    Get category and subcategory based on description keywords
    
    Args:
        description: Transaction description
        
    Returns:
        Tuple of (category, subcategory) or (None, None)
    """
    description_lower = description.lower()
    
    # Check exact mappings first
    for mapping, category_path in CATEGORY_MAPPINGS.items():
        if mapping.lower() in description_lower:
            category, subcategory = category_path.split('.')
            return category, subcategory
    
    # Check keyword patterns
    for category, cat_info in TRANSACTION_CATEGORIES.items():
        for subcategory, subcat_info in cat_info['subcategories'].items():
            for keyword in subcat_info['keywords']:
                if keyword.lower() in description_lower:
                    return category, subcategory
    
    return None, None
