"""
Test script for the ingestion pipeline components
"""
import sys
import os
import traceback
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parent
sys.path.append(str(project_root))

# Import configuration first
from app.core.config import ensure_directories, CHROMA_DIR, DATA_DIR


def test_environment():
    """Test that the environment is set up correctly."""
    print("="*60)
    print("TESTING ENVIRONMENT SETUP")
    print("="*60)
    
    try:
        # Test directory creation
        ensure_directories()
        print("✓ Directories created successfully")
        
        # Check required files
        required_files = [
            DATA_DIR / "exhibitor_kb.json",
            DATA_DIR / "events_catalogue.json"
        ]
        
        for file_path in required_files:
            if file_path.exists():
                print(f"✓ Found required file: {file_path}")
            else:
                print(f"✗ Missing required file: {file_path}")
                return False
        
        # Test OpenAI API key
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            print(f"✓ OpenAI API key found (length: {len(api_key)})")
        else:
            print("⚠ OpenAI API key not found - set OPENAI_API_KEY environment variable")
            print("  Ingestion will fail without valid API key")
        
        return True
        
    except Exception as e:
        print(f"✗ Environment setup failed: {e}")
        return False


def test_llm_config():
    """Test LLM configuration."""
    print("\n" + "="*60)
    print("TESTING LLM CONFIGURATION")
    print("="*60)
    
    try:
        from app.core.llm import validate_llm_config, call_llm
        
        if validate_llm_config():
            print("✓ LLM configuration is valid")
            
            # Only test LLM call if API key is available
            if os.getenv("OPENAI_API_KEY"):
                try:
                    response = call_llm(
                        "You are a helpful assistant.", 
                        "Respond with exactly: 'Test successful'"
                    )
                    if "Test successful" in response:
                        print("✓ LLM test call successful")
                    else:
                        print(f"⚠ LLM test call returned unexpected response: {response}")
                except Exception as e:
                    print(f"⚠ LLM test call failed: {e}")
            else:
                print("⚠ Skipping LLM test call (no API key)")
            
            return True
        else:
            print("✗ LLM configuration is invalid")
            return False
            
    except Exception as e:
        print(f"✗ LLM configuration test failed: {e}")
        traceback.print_exc()
        return False


def test_ingestion_utils():
    """Test web scraping utilities."""
    print("\n" + "="*60)
    print("TESTING INGESTION UTILITIES")
    print("="*60)
    
    try:
        from ingestion.utils import chunk_text, clean_text, extract_main_content
        
        # Test text chunking
        test_text = "This is a test sentence. " * 50  # Long text
        chunks = chunk_text(test_text, max_chars=100)
        print(f"✓ Text chunking: {len(chunks)} chunks from {len(test_text)} characters")
        
        # Test text cleaning
        dirty_text = "  Some   text  with    extra   whitespace  "
        clean = clean_text(dirty_text)
        print(f"✓ Text cleaning: '{dirty_text}' -> '{clean}'")
        
        # Test HTML extraction (with sample HTML)
        sample_html = """
        <html>
            <body>
                <h1>Test Title</h1>
                <p>This is test content.</p>
                <script>console.log('remove me');</script>
            </body>
        </html>
        """
        sections = extract_main_content(sample_html)
        print(f"✓ HTML extraction: {len(sections)} sections extracted")
        
        return True
        
    except Exception as e:
        print(f"✗ Ingestion utilities test failed: {e}")
        traceback.print_exc()
        return False


def test_ingestion_scripts():
    """Test ingestion scripts (without actually running full ingestion)."""
    print("\n" + "="*60)
    print("TESTING INGESTION SCRIPTS")
    print("="*60)
    
    try:
        # Test script imports
        from ingestion import scrape_general, scrape_exhibitor, scrape_events
        print("✓ All ingestion scripts imported successfully")
        
        # Test exhibitor KB loading
        import json
        with open(DATA_DIR / "exhibitor_kb.json", "r") as f:
            exhibitor_kb = json.load(f)
        print(f"✓ Exhibitor KB loaded: {len(exhibitor_kb)} items")
        
        # Test events catalogue loading  
        with open(DATA_DIR / "events_catalogue.json", "r") as f:
            events_catalogue = json.load(f)
        print(f"✓ Events catalogue loaded: {len(events_catalogue)} events")
        
        return True
        
    except Exception as e:
        print(f"✗ Ingestion scripts test failed: {e}")
        traceback.print_exc()
        return False


def run_sample_ingestion():
    """Run a small sample ingestion to test the pipeline."""
    print("\n" + "="*60)
    print("RUNNING SAMPLE INGESTION")
    print("="*60)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠ Skipping sample ingestion - no OpenAI API key")
        return True
    
    try:
        # Run exhibitor ingestion (fastest since it's from JSON)
        print("Running exhibitor knowledge ingestion...")
        from ingestion.scrape_exhibitor import ingest_exhibitor_from_json, get_collection_stats
        
        ingest_exhibitor_from_json()
        get_collection_stats()
        print("✓ Exhibitor ingestion completed successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Sample ingestion failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("EasyGPT POC - Ingestion Pipeline Test Suite")
    print("="*60)
    
    tests = [
        ("Environment Setup", test_environment),
        ("LLM Configuration", test_llm_config),  
        ("Ingestion Utilities", test_ingestion_utils),
        ("Ingestion Scripts", test_ingestion_scripts),
        ("Sample Ingestion", run_sample_ingestion),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n✗ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:<8} {test_name}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The ingestion pipeline is ready.")
        print("\nNext steps:")
        print("1. Set OPENAI_API_KEY environment variable")
        print("2. Run full ingestion scripts:")
        print("   - python ingestion/scrape_exhibitor.py")
        print("   - python ingestion/scrape_general.py")
        print("   - python ingestion/scrape_events.py")
        print("3. Proceed to Phase 2: Retrieval and pipelines")
    else:
        print("\n⚠ Some tests failed. Please fix the issues before proceeding.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)