"""
Test script for Power BI integration
"""

import pandas as pd
import os
from pathlib import Path

def test_csv_files():
    """Test if the generated CSV files are valid and contain expected data"""
    
    print("🧪 Testing Power BI Integration...")
    
    # Check if powerbi_data directory exists
    if not os.path.exists("powerbi_data"):
        print("❌ powerbi_data directory not found")
        return False
    
    # Check transactions CSV
    transactions_dir = Path("powerbi_data/transactions")
    if not transactions_dir.exists():
        print("❌ transactions directory not found")
        return False
    
    csv_files = list(transactions_dir.glob("*.csv"))
    if not csv_files:
        print("❌ No CSV files found in transactions directory")
        return False
    
    print(f"✅ Found {len(csv_files)} transaction CSV files")
    
    # Test loading the first CSV file
    try:
        df = pd.read_csv(csv_files[0])
        print(f"✅ Successfully loaded CSV with {len(df)} rows and {len(df.columns)} columns")
        
        # Check required columns
        required_columns = ['date', 'description', 'amount', 'transaction_type', 'category']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ Missing required columns: {missing_columns}")
            return False
        
        print("✅ All required columns present")
        
        # Check data types
        print(f"📊 Data types:")
        for col in ['date', 'amount', 'transaction_type', 'category']:
            if col in df.columns:
                print(f"   {col}: {df[col].dtype}")
        
        # Check transaction types
        if 'transaction_type' in df.columns:
            transaction_types = df['transaction_type'].unique()
            print(f"💰 Transaction types: {list(transaction_types)}")
        
        # Check categories
        if 'category' in df.columns:
            categories = df['category'].value_counts()
            print(f"📂 Top categories:")
            for cat, count in categories.head(5).items():
                print(f"   {cat}: {count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error loading CSV: {str(e)}")
        return False

def test_summary_files():
    """Test summary CSV files"""
    
    print("\n📊 Testing Summary Files...")
    
    summary_dir = Path("powerbi_data/summary")
    if not summary_dir.exists():
        print("❌ summary directory not found")
        return False
    
    summary_files = list(summary_dir.glob("*.csv"))
    if not summary_files:
        print("❌ No summary CSV files found")
        return False
    
    print(f"✅ Found {len(summary_files)} summary CSV files")
    
    # Test loading summary
    try:
        df = pd.read_csv(summary_files[0])
        print(f"✅ Summary loaded: {len(df)} metrics")
        
        # Check metrics
        if 'metric' in df.columns and 'value' in df.columns:
            print("📈 Summary metrics:")
            for _, row in df.iterrows():
                print(f"   {row['metric']}: {row['value']} {row.get('currency', '')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error loading summary: {str(e)}")
        return False

def test_powerbi_ready():
    """Test if data is ready for Power BI consumption"""
    
    print("\n🎯 Testing Power BI Readiness...")
    
    # Check file structure
    required_dirs = ['transactions', 'summary', 'analysis', 'processed_pdfs']
    for dir_name in required_dirs:
        dir_path = Path(f"powerbi_data/{dir_name}")
        if dir_path.exists():
            files = list(dir_path.glob("*"))
            print(f"✅ {dir_name}: {len(files)} files")
        else:
            print(f"❌ {dir_name}: directory not found")
    
    # Check for configuration files
    config_files = list(Path("powerbi_data").glob("*_powerbi_config.json"))
    if config_files:
        print(f"✅ Found {len(config_files)} Power BI configuration files")
    else:
        print("⚠️  No Power BI configuration files found")
    
    return True

def main():
    """Run all tests"""
    
    print("🚀 Power BI Integration Test Suite")
    print("=" * 50)
    
    # Test CSV files
    csv_test = test_csv_files()
    
    # Test summary files
    summary_test = test_summary_files()
    
    # Test Power BI readiness
    powerbi_test = test_powerbi_ready()
    
    print("\n" + "=" * 50)
    print("📋 Test Results:")
    print(f"   CSV Files: {'✅ PASS' if csv_test else '❌ FAIL'}")
    print(f"   Summary Files: {'✅ PASS' if summary_test else '❌ FAIL'}")
    print(f"   Power BI Ready: {'✅ PASS' if powerbi_test else '❌ FAIL'}")
    
    if all([csv_test, summary_test, powerbi_test]):
        print("\n🎉 All tests passed! Your data is ready for Power BI!")
        print("\n📖 Next steps:")
        print("   1. Open Power BI Desktop")
        print("   2. Go to Get Data → Text/CSV")
        print("   3. Select files from powerbi_data/transactions/")
        print("   4. Build your dashboard!")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
    
    return all([csv_test, summary_test, powerbi_test])

if __name__ == "__main__":
    main()
