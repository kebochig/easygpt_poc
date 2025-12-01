"""
Startup initialization for EasyGPT POC
Automatically ingests data and prepares the RAG system
"""
import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[2]
sys.path.append(str(project_root))

from app.core.config import ensure_directories
from app.core.retrieval import get_collection_stats


def run_general_kb_ingestion():
    """Run general knowledge base ingestion."""
    print("🏢 Ingesting General Knowledge Base...")
    
    try:
        from ingestion.ingest_general_curated import ingest_general_from_curated
        ingest_general_from_curated()
        print("✅ General KB: Ingestion completed")
        return True
    except Exception as e:
        print(f"❌ General KB: Ingestion failed - {e}")
        return False


def run_exhibitor_kb_ingestion():
    """Run exhibitor knowledge base ingestion."""
    print("🎪 Ingesting Exhibitor Knowledge Base...")
    
    try:
        from ingestion.scrape_exhibitor import ingest_exhibitor_from_json
        ingest_exhibitor_from_json()
        print("✅ Exhibitor KB: Ingestion completed")
        return True
    except Exception as e:
        print(f"❌ Exhibitor KB: Ingestion failed - {e}")
        return False


def run_sample_event_content_ingestion():
    """Create sample event content for demonstration."""
    print("📅 Creating Sample Event Content...")
    
    try:
        # Create sample event content in ChromaDB for a few events
        from langchain_community.vectorstores import Chroma
        from app.core.embeddings import get_embeddings
        from app.core.config import CHROMA_DIR, COLLECTION_EVENTS
        
        # Sample event content for demonstration
        sample_event_data = [
            {
                "event_id": "evt_be_empack_25",
                "event_name": "Empack Brussels 2025",
                "title": "About Empack Brussels",
                "content": "Empack Brussels 2025 is Belgium's premier packaging exhibition bringing together packaging professionals, suppliers, and technology providers. The event showcases the latest innovations in packaging materials, machinery, design, and sustainability solutions. Visitors can explore cutting-edge packaging technologies, meet leading suppliers, and discover sustainable packaging alternatives.",
                "category": "event_overview"
            },
            {
                "event_id": "evt_nl_logistica_25", 
                "event_name": "Logistica Amsterdam 2025",
                "title": "About Logistica Amsterdam",
                "content": "Logistica Amsterdam 2025 is the Netherlands' leading logistics and supply chain event. The exhibition features innovations in warehousing, transport, and distribution technology. Attendees include logistics professionals, supply chain managers, and technology providers exploring the latest solutions in automated warehousing, transport optimization, and supply chain digitalization.",
                "category": "event_overview"
            },
            {
                "event_id": "evt_nl_security_25",
                "event_name": "Security Rotterdam 2025", 
                "title": "About Security Rotterdam",
                "content": "Security Rotterdam 2025 focuses on security and safety solutions for professional communities. The event showcases surveillance systems, access control technology, cybersecurity solutions, and safety equipment. Security professionals, facility managers, and technology integrators gather to explore the latest in physical and digital security innovations.",
                "category": "event_overview"
            }
        ]
        
        embeddings = get_embeddings()
        events_store = Chroma(
            collection_name=COLLECTION_EVENTS,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        
        provider_info = embeddings.get_provider_info()
        print(f"✅ Using {provider_info['provider']} embeddings for events content")
        
        docs = []
        metadatas = []
        
        for item in sample_event_data:
            docs.append(item["content"])
            metadatas.append({
                "id": f"sample_{item['event_id']}",
                "title": item["title"],
                "category": item["category"],
                "topic": "event_info",
                "source_url": f"https://www.easyfairs.com/events/{item['event_id']}/about",
                "source_type": "sample",
                "event_id": item["event_id"],
                "event_name": item["event_name"],
                "language": "en",
                "tags": f"event, sample, {item['event_id']}"
            })
        
        events_store.add_texts(docs, metadatas=metadatas)
        events_store.persist()
        
        print(f"✅ Events Content: Added {len(docs)} sample event documents")
        return True
        
    except Exception as e:
        print(f"❌ Events Content: Creation failed - {e}")
        return False


def initialize_all_collections():
    """Initialize all knowledge bases if not already populated."""
    print("🚀 EASYGPT POC - AUTOMATIC INITIALIZATION")
    print("="*60)
    
    # Ensure directories exist
    ensure_directories()
    
    # Check current state
    stats = get_collection_stats()
    
    print("📊 Current ChromaDB Status:")
    for collection_name, info in stats.items():
        status = "✅ Populated" if info["count"] > 0 else "⚠️ Empty"
        print(f"  {collection_name}: {status} ({info['count']} documents)")
    
    # Determine what needs to be ingested
    needs_ingestion = []
    
    if stats["general"]["count"] == 0:
        needs_ingestion.append("general")
    
    if stats["exhibitor"]["count"] == 0:
        needs_ingestion.append("exhibitor")
    
    if stats["events"]["count"] == 0:
        needs_ingestion.append("events")
    
    if not needs_ingestion:
        print("\n🎉 All collections already populated!")
        return True
    
    print(f"\n📥 Starting ingestion for: {', '.join(needs_ingestion)}")
    print("="*60)
    
    success_count = 0
    total_count = len(needs_ingestion)
    
    # Run ingestion scripts as needed
    if "general" in needs_ingestion:
        if run_general_kb_ingestion():
            success_count += 1
    
    if "exhibitor" in needs_ingestion:
        if run_exhibitor_kb_ingestion():
            success_count += 1
    
    if "events" in needs_ingestion:
        if run_sample_event_content_ingestion():
            success_count += 1
    
    # Final status
    print("="*60)
    print("📊 INITIALIZATION SUMMARY")
    print("="*60)
    
    if success_count == total_count:
        print(f"🎉 SUCCESS: All {total_count} knowledge bases initialized!")
        
        # Verify final state
        final_stats = get_collection_stats()
        total_docs = sum(info["count"] for info in final_stats.values())
        
        print(f"📈 Total Knowledge Items: {total_docs}")
        print("✅ RAG system fully operational")
        print("✅ Vector search enabled")
        print("✅ AI responses available")
        
        return True
    else:
        print(f"⚠️ Partial success: {success_count}/{total_count} collections initialized")
        print("🔧 Some features may use demo responses")
        return False


def check_system_health():
    """Perform comprehensive system health check."""
    print("\n🔍 SYSTEM HEALTH CHECK")
    print("="*40)
    
    health = {
        "api_keys": False,
        "collections": False,
        "data_files": False,
        "dependencies": False
    }
    
    try:
        # Check API keys
        from app.core.config import OPENAI_API_KEY, OPENROUTER_API_KEY
        has_openai = OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key-here"
        has_openrouter = OPENROUTER_API_KEY and OPENROUTER_API_KEY != "your-openrouter-api-key-here"
        
        health["api_keys"] = has_openai or has_openrouter
        api_status = "✅" if health["api_keys"] else "⚠️"
        print(f"{api_status} API Keys: OpenAI({has_openai}) | OpenRouter({has_openrouter})")
        
        # Check collections
        stats = get_collection_stats()
        total_docs = sum(info["count"] for info in stats.values() if info["available"])
        health["collections"] = total_docs > 30  # Should have at least 30+ docs
        
        collections_status = "✅" if health["collections"] else "❌"
        print(f"{collections_status} Collections: {total_docs} total documents")
        
        # Check data files
        from app.core.config import DATA_DIR
        required_files = ["general_kb.json", "exhibitor_kb.json", "events_catalogue.json"]
        existing_files = [f for f in required_files if (DATA_DIR / f).exists()]
        health["data_files"] = len(existing_files) == len(required_files)
        
        files_status = "✅" if health["data_files"] else "❌"
        print(f"{files_status} Data Files: {len(existing_files)}/{len(required_files)} present")
        
        # Check dependencies
        try:
            import streamlit
            import langchain
            import chromadb
            health["dependencies"] = True
            print("✅ Dependencies: All required packages available")
        except Exception as e:
            print(f"❌ Dependencies: Missing packages - {e}")
        
    except Exception as e:
        print(f"❌ Health Check Error: {e}")
    
    # Overall health
    healthy_components = sum(health.values())
    total_components = len(health)
    
    if healthy_components == total_components:
        print(f"\n🎉 SYSTEM HEALTH: Excellent ({healthy_components}/{total_components})")
    elif healthy_components >= 3:
        print(f"\n✅ SYSTEM HEALTH: Good ({healthy_components}/{total_components})")
    else:
        print(f"\n⚠️ SYSTEM HEALTH: Needs attention ({healthy_components}/{total_components})")
    
    return health


if __name__ == "__main__":
    print("🚀 Running EasyGPT POC initialization...")
    
    # Initialize collections
    init_success = initialize_all_collections()
    
    # Check system health
    health = check_system_health()
    
    if init_success and health["collections"]:
        print("\n🎉 EasyGPT POC is ready for use!")
        print("🌐 Launch Streamlit app to begin chatting")
    else:
        print("\n⚠️ Some initialization issues detected")
        print("🔧 System will work but may use fallback responses")