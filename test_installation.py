"""
Test script to verify installation and basic functionality
"""

def test_imports():
    """Test if all required modules can be imported"""
    try:
        print("Testing imports...")
        
        # Test ETL agents
        from agents.extraction_agent import ExtractionAgent
        from agents.mapping_agent import MappingAgent
        from agents.cleaning_agent import CleaningAgent
        from agents.analysis_agent import AnalysisAgent
        
        # Test utilities
        from utils.helpers import format_currency, format_percentage
        
        # Test configuration
        from config.categories import get_category_hierarchy, get_category_mappings
        
        print("✅ All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_agent_initialization():
    """Test if agents can be initialized"""
    try:
        print("Testing agent initialization...")
        
        from agents.extraction_agent import ExtractionAgent
        from agents.mapping_agent import MappingAgent
        from agents.cleaning_agent import CleaningAgent
        from agents.analysis_agent import AnalysisAgent
        
        # Initialize agents
        extraction_agent = ExtractionAgent()
        mapping_agent = MappingAgent()
        cleaning_agent = CleaningAgent()
        analysis_agent = AnalysisAgent()
        
        print("✅ All agents initialized successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Agent initialization error: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    try:
        print("Testing configuration...")
        
        from config.categories import get_category_hierarchy, get_category_mappings
        
        # Load configurations
        categories = get_category_hierarchy()
        mappings = get_category_mappings()
        
        if categories and mappings:
            print(f"✅ Configuration loaded: {len(categories)} categories, {len(mappings)} mappings")
            return True
        else:
            print("❌ Configuration is empty")
            return False
            
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_utility_functions():
    """Test utility functions"""
    try:
        print("Testing utility functions...")
        
        from utils.helpers import format_currency, format_percentage
        
        # Test currency formatting
        assert format_currency(1000) == "₹1.0K"
        assert format_currency(100000) == "₹1.0L"
        assert format_currency(10000000) == "₹1.00Cr"
        
        # Test percentage formatting
        assert format_percentage(0.25) == "25.00%"
        assert format_percentage(50) == "50.00%"
        
        print("✅ Utility functions working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Utility function error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Personal Financial Dashboard Installation...")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Agent Initialization Test", test_agent_initialization),
        ("Configuration Test", test_configuration),
        ("Utility Functions Test", test_utility_functions)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is successful.")
        print("\n🚀 You can now run the dashboard with:")
        print("   streamlit run main.py")
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        print("\n💡 Common solutions:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Check Python version (3.8+ required)")
        print("   3. Ensure all files are in the correct directory structure")

if __name__ == "__main__":
    main()
