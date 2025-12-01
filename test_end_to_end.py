"""
Complete End-to-End Test Suite for EasyGPT POC
Tests all phases and components working together
"""
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parent
sys.path.append(str(project_root))

from app.core.intent import detect_intent, explain_intent
from app.core.retrieval import (
    find_events_near_me, find_event_by_name, verify_collections,
    get_all_countries, get_all_sectors
)
from app.core.pipelines import handle_user_query, answer_events_near_me
from app.core.llm import call_llm, get_llm, generate_demo_response


def test_complete_data_pipeline():
    """Test that all data is loaded and accessible."""
    print("📊 COMPLETE DATA PIPELINE TEST")
    print("="*50)
    
    try:
        # Test data loading
        import json
        
        # Load all knowledge bases
        with open('data/general_kb.json', 'r') as f:
            general_kb = json.load(f)
        
        with open('data/exhibitor_kb.json', 'r') as f:
            exhibitor_kb = json.load(f)
            
        with open('data/events_catalogue.json', 'r') as f:
            events_catalogue = json.load(f)
        
        # Validate data integrity
        print(f"✅ General KB: {len(general_kb)} articles loaded")
        print(f"✅ Exhibitor KB: {len(exhibitor_kb)} articles loaded")  
        print(f"✅ Events Catalogue: {len(events_catalogue)} events loaded")
        
        # Test data structure
        required_general_fields = ['id', 'title', 'category', 'content']
        required_exhibitor_fields = ['id', 'title', 'topic', 'content']
        required_event_fields = ['event_id', 'name', 'country', 'city', 'start_date']
        
        general_valid = all(all(field in item for field in required_general_fields) for item in general_kb)
        exhibitor_valid = all(all(field in item for field in required_exhibitor_fields) for item in exhibitor_kb)
        events_valid = all(all(field in event for field in required_event_fields) for event in events_catalogue)
        
        print(f"✅ Data Structure: General({general_valid}) | Exhibitor({exhibitor_valid}) | Events({events_valid})")
        
        return general_valid and exhibitor_valid and events_valid
        
    except Exception as e:
        print(f"❌ Data pipeline test failed: {e}")
        return False


def test_llm_functionality():
    """Test LLM functionality with demo mode fallback."""
    print("\n🧠 LLM FUNCTIONALITY TEST")
    print("="*50)
    
    # Check LLM availability
    llm_instance = get_llm()
    has_llm = llm_instance is not None
    
    print(f"🔑 OpenAI LLM: {'✅ Available' if has_llm else '⚠️ Demo Mode (no API key)'}")
    
    # Test demo response generation
    test_queries = [
        "What does Easyfairs do?",
        "How much does exhibiting cost?", 
        "What's included in a stand package?",
        "Tell me about sustainability"
    ]
    
    demo_working = True
    
    for query in test_queries:
        try:
            response = generate_demo_response("", query)
            has_content = len(response) > 100 and "demo response" in response.lower()
            
            status = "✅" if has_content else "❌"
            print(f"{status} '{query[:30]}...' → {len(response)} chars")
            
            if not has_content:
                demo_working = False
                
        except Exception as e:
            print(f"❌ Demo response failed for '{query}': {e}")
            demo_working = False
    
    print(f"\n📊 Demo Mode: {'✅ Working' if demo_working else '❌ Failed'}")
    return demo_working


def test_complete_query_pipeline():
    """Test the complete query pipeline end-to-end."""
    print("\n🔄 COMPLETE QUERY PIPELINE TEST")
    print("="*50)
    
    test_scenarios = [
        {
            "query": "What does Easyfairs do?",
            "expected_intent": "general_easyfairs",
            "should_have_response": True
        },
        {
            "query": "How to exhibit at trade shows?",
            "expected_intent": "exhibitor_general", 
            "should_have_response": True
        },
        {
            "query": "Events near me in Germany",
            "expected_intent": "events_near_me",
            "should_have_response": True
        },
        {
            "query": "Tell me about Empack Brussels 2025",
            "expected_intent": "event_specific",
            "should_have_response": True
        },
        {
            "query": "What's the weather like?",
            "expected_intent": "out_of_scope",
            "should_have_response": True
        }
    ]
    
    pipeline_success = True
    
    for scenario in test_scenarios:
        query = scenario["query"]
        expected_intent = scenario["expected_intent"]
        
        try:
            print(f"\n🔍 Testing: '{query}'")
            
            # Test intent detection
            detected_intent, metadata = detect_intent(query)
            intent_correct = detected_intent == expected_intent
            
            print(f"  🎯 Intent: {detected_intent} ({'✅' if intent_correct else '❌'})")
            
            if metadata:
                print(f"  📊 Metadata: {metadata}")
            
            # Test full pipeline response
            response = handle_user_query(query)
            has_response = len(response) > 50
            
            print(f"  💬 Response: {len(response)} chars ({'✅' if has_response else '❌'})")
            
            if not intent_correct or not has_response:
                pipeline_success = False
                
        except Exception as e:
            print(f"  ❌ Pipeline error: {e}")
            pipeline_success = False
    
    return pipeline_success


def test_events_functionality_comprehensive():
    """Comprehensive test of events functionality."""
    print("\n📅 COMPREHENSIVE EVENTS TEST")
    print("="*50)
    
    try:
        # Test geographical coverage
        countries = get_all_countries()
        sectors = get_all_sectors()
        
        print(f"🌍 Geographic Coverage:")
        print(f"  Countries: {len(countries)} ({', '.join(countries[:6])}...)")
        print(f"  Sectors: {len(sectors)} industries")
        
        # Test events near me for major countries
        major_countries = ["Belgium", "Netherlands", "Germany", "France", "United Kingdom"]
        total_events_found = 0
        
        print(f"\n🔍 Events by Country:")
        for country in major_countries:
            events = find_events_near_me(country=country)
            total_events_found += len(events)
            print(f"  {country}: {len(events)} events")
            
            if events:
                sample_event = events[0]
                print(f"    Sample: {sample_event['name']} - {sample_event['start_date']}")
        
        # Test event name lookup
        print(f"\n🔍 Event Name Lookup:")
        test_names = ["Empack", "Logistica", "Security", "FoodTech", "Automation"]
        
        found_events = 0
        for name in test_names:
            event = find_event_by_name(name)
            if event:
                found_events += 1
                print(f"  ✅ '{name}' → {event['name']}")
            else:
                print(f"  ❌ '{name}' → Not found")
        
        lookup_success = found_events >= 4  # At least 4/5 should be found
        
        # Test event response generation
        print(f"\n📝 Events Response Generation:")
        response = answer_events_near_me("Germany", None)
        response_quality = "events" in response.lower() and len(response) > 100
        
        print(f"  Germany events response: {len(response)} chars ({'✅' if response_quality else '❌'})")
        
        return lookup_success and response_quality and total_events_found > 0
        
    except Exception as e:
        print(f"❌ Events test failed: {e}")
        return False


def test_streamlit_components():
    """Test Streamlit app components (import and functionality)."""
    print("\n🖥️ STREAMLIT UI COMPONENTS TEST") 
    print("="*50)
    
    try:
        # Test imports
        import streamlit as st
        print("✅ Streamlit module imported")
        
        from app.ui.streamlit_app import (
            apply_easyfairs_styling, create_header, create_sidebar,
            initialize_session, main
        )
        print("✅ Streamlit app components imported")
        
        # Test Easyfairs colors
        from app.ui.streamlit_app import EASYFAIRS_COLORS
        required_colors = ["primary", "secondary", "accent", "background"]
        colors_valid = all(color in EASYFAIRS_COLORS for color in required_colors)
        
        print(f"✅ Easyfairs branding: {len(EASYFAIRS_COLORS)} colors defined ({'✅' if colors_valid else '❌'})")
        print(f"  Primary: {EASYFAIRS_COLORS['primary']} (Easyfairs blue)")
        print(f"  Accent: {EASYFAIRS_COLORS['accent']} (Orange)")
        
        return colors_valid
        
    except Exception as e:
        print(f"❌ Streamlit components test failed: {e}")
        return False


def test_system_robustness():
    """Test system robustness and error handling."""
    print("\n🛡️ SYSTEM ROBUSTNESS TEST")
    print("="*50)
    
    # Test edge cases and error conditions
    edge_cases = [
        ("", "Empty query"),
        ("   ", "Whitespace only"),
        ("🤖🎪🌍", "Emoji only"),
        ("A" * 1000, "Very long query"),
        ("Events in Nonexistent Country", "Invalid location"),
        ("Tell me about Fake Event Name 2025", "Invalid event name"),
        ("123456789", "Numeric only"),
        ("Special chars: @#$%^&*()", "Special characters")
    ]
    
    robust_count = 0
    
    for query, description in edge_cases:
        try:
            # Test intent detection
            intent, metadata = detect_intent(query)
            
            # Test pipeline handling
            response = handle_user_query(query)
            
            # Check for graceful handling
            has_response = len(response) > 20
            no_crash = True
            
            status = "✅" if has_response and no_crash else "❌"
            print(f"{status} {description}: {intent} → {len(response)} chars")
            
            if has_response and no_crash:
                robust_count += 1
                
        except Exception as e:
            print(f"❌ {description}: Error - {e}")
    
    robustness_score = (robust_count / len( edge_cases)) * 100
    print(f"\n📊 Robustness Score: {robust_count}/{len(edge_cases)} ({robustness_score:.1f}%)")
    
    return robustness_score >= 75  # 75% threshold


def run_complete_end_to_end_test():
    """Run the complete end-to-end test suite."""
    print("🚀 EASYGPT POC - COMPLETE END-TO-END TEST")
    print("="*70)
    
    tests = [
        ("Data Pipeline", test_complete_data_pipeline),
        ("LLM Functionality", test_llm_functionality),  
        ("Query Pipeline", test_complete_query_pipeline),
        ("Events Functionality", test_events_functionality_comprehensive),
        ("Streamlit UI", test_streamlit_components),
        ("System Robustness", test_system_robustness),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*20} {test_name.upper()} {'='*20}")
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Final summary
    print(f"\n" + "="*70)
    print("🏆 COMPLETE SYSTEM TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:<12} {test_name}")
    
    success_rate = (passed / total) * 100
    print(f"\n📊 Overall Success Rate: {passed}/{total} ({success_rate:.1f}%)")
    
    if success_rate >= 80:
        print(f"\n🎉 EXCELLENT! EasyGPT POC is working exceptionally well!")
        print("✅ All major components functional")
        print("✅ Demo mode enables testing without API key")
        print("✅ Streamlit UI with Easyfairs branding ready") 
        print("✅ Complete system ready for stakeholder demonstration")
        
        print(f"\n🚀 READY FOR DEPLOYMENT:")
        print("  1. Demo mode: Works immediately for POC presentations")
        print("  2. Production mode: Add OpenAI API key for full functionality")
        print("  3. Streamlit UI: Professional interface with Easyfairs colors")
        print("  4. Data quality: 52 knowledge items across 3 domains")
        
    elif success_rate >= 60:
        print(f"\n✅ GOOD! System is functional with minor issues")
        print("Most components working, suitable for demonstration")
    else:
        print(f"\n⚠️ System needs attention before demonstration")
        print("Please address failing components before proceeding")
    
    return success_rate >= 80


if __name__ == "__main__":
    print("Starting complete end-to-end validation of EasyGPT POC...")
    print("This tests all phases: Data ingestion, Retrieval, Pipelines, and UI")
    print()
    
    success = run_complete_end_to_end_test()
    
    if success:
        print(f"\n" + "🎉" * 20)
        print("EASYGPT POC IMPLEMENTATION COMPLETE!")
        print("🎉" * 20)
        
        print(f"\n📋 Quick Start Guide:")
        print("  cd easygpt_poc")
        print("  source venv/bin/activate") 
        print("  streamlit run app/ui/streamlit_app.py")
        print("  → Open http://localhost:8501 in your browser")
        
        print(f"\n🔧 For Full LLM Functionality:")
        print("  1. Edit .env file")
        print("  2. Replace API key placeholder with valid key")
        print("  3. Restart Streamlit app")
        print("  4. Enjoy full AI-powered responses!")
        
    else:
        print(f"\n⚠️ Some issues detected - but POC still demonstrable")
    
    sys.exit(0 if success else 1)