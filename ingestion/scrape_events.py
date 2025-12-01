"""
Events content scraping and ingestion script for EasyGPT POC
"""
import sys
import os
import json
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from app.core.config import (
    CHROMA_DIR, COLLECTION_EVENTS, EMBEDDING_MODEL,
    DATA_DIR, ensure_directories
)
from ingestion.utils import fetch_html, extract_main_content, chunk_text, clean_text


# Event pages to scrape - subset for POC
EVENT_PAGES = [
    {
        "event_id": "evt_be_packaging_2025",
        "name": "Empack Brussels 2025",
        "urls": [
            "https://www.easyfairs.com/empack-brussels/2025/about-event",
            "https://www.easyfairs.com/empack-brussels/2025/visitor-info", 
            "https://www.easyfairs.com/empack-brussels/2025/exhibit-info"
        ]
    },
    {
        "event_id": "evt_nl_logistics_2026",
        "name": "Logistica Netherlands 2026",
        "urls": [
            "https://www.easyfairs.com/logistica-netherlands/2026/about-event",
            "https://www.easyfairs.com/logistica-netherlands/2026/visitor-info",
            "https://www.easyfairs.com/logistica-netherlands/2026/exhibit-info"
        ]
    },
    {
        "event_id": "evt_de_security_2026", 
        "name": "Security Essen 2026",
        "urls": [
            "https://www.easyfairs.com/security-essen/2026/about-event",
            "https://www.easyfairs.com/security-essen/2026/visitor-info",
            "https://www.easyfairs.com/security-essen/2026/exhibit-info"
        ]
    },
    {
        "event_id": "evt_uk_cleaning_2026",
        "name": "Cleaning Show London 2026", 
        "urls": [
            "https://www.easyfairs.com/cleaning-show-london/2026/about-event",
            "https://www.easyfairs.com/cleaning-show-london/2026/visitor-info"
        ]
    },
    # Add more events as needed for POC
]


# Sample event content for POC (in case web scraping fails)
SAMPLE_EVENT_CONTENT = {
    "evt_be_packaging_2025": {
        "about": "Empack Brussels 2025 is the leading packaging exhibition in Belgium, bringing together packaging professionals, suppliers, and technology providers. The event showcases the latest innovations in packaging materials, machinery, design, and sustainability solutions.",
        "visitor_info": "Event Location: Brussels Expo, Brussels, Belgium. Dates: December 15-16, 2025. Opening Hours: 9:00 AM - 5:00 PM both days. Free registration for qualified trade visitors. Parking available on-site. Public transport: Metro line 6 to Heysel.",
        "exhibit_info": "Exhibition space available from 9m² to 100m² stands. All-in packages include stand construction, furniture, lighting, and power. Lead retrieval systems available. Setup: December 14, 2025. For exhibitor information contact the sales team."
    },
    "evt_nl_logistics_2026": {
        "about": "Logistica Netherlands 2026 is the premier logistics and supply chain event in the Netherlands, featuring the latest innovations in warehousing, transport, and distribution technology. Connect with industry leaders and discover cutting-edge solutions.",
        "visitor_info": "Event Location: Jaarbeurs Utrecht, Netherlands. Dates: January 14-16, 2026. Opening Hours: 9:00 AM - 6:00 PM. Free entry for trade professionals. Easy access by train - Utrecht Central Station 10 minutes walk.",
        "exhibit_info": "Modern exhibition facilities with flexible stand options. Comprehensive exhibitor services including marketing support, lead generation tools, and networking opportunities. Early bird discounts available."
    },
    "evt_de_security_2026": {
        "about": "Security Essen 2026 is Europe's leading security trade fair, showcasing the latest in security technology, surveillance systems, access control, and safety solutions. A must-attend event for security professionals.",
        "visitor_info": "Event Location: Messe Essen, Germany. Dates: January 22-24, 2026. Trade visitors only. Registration required. Conference program included. Hotel accommodations available through official partners.",
        "exhibit_info": "State-of-the-art exhibition halls with full technical support. Opportunities for product demonstrations and live presentations. Comprehensive visitor marketing program ensures qualified attendance."
    }
}


def get_page_category(url: str) -> str:
    """
    Determine the category based on URL structure.
    
    Args:
        url: The page URL
        
    Returns:
        Category string
    """
    url_lower = url.lower()
    
    if "about" in url_lower or "event" in url_lower:
        return "event_overview"
    elif "visitor" in url_lower or "visit" in url_lower:
        return "visitor_information" 
    elif "exhibit" in url_lower or "exhibitor" in url_lower:
        return "exhibitor_information"
    else:
        return "event_general"


def scrape_event_content(event_info: dict) -> list:
    """
    Scrape content for a specific event.
    
    Args:
        event_info: Dictionary containing event details and URLs
        
    Returns:
        List of (content, metadata) tuples
    """
    event_id = event_info["event_id"]
    event_name = event_info["name"]
    scraped_content = []
    
    print(f"\nProcessing event: {event_name} ({event_id})")
    
    for url in event_info["urls"]:
        try:
            print(f"  Scraping: {url}")
            
            # Attempt to fetch HTML
            html = fetch_html(url)
            
            if html:
                sections = extract_main_content(html)
                print(f"    Extracted {len(sections)} sections")
                
                for section_title, text in sections.items():
                    cleaned_text = clean_text(text)
                    
                    if len(cleaned_text) < 50:  # Skip very short sections
                        continue
                    
                    chunks = chunk_text(cleaned_text, max_chars=800)
                    category = get_page_category(url)
                    
                    for i, chunk in enumerate(chunks):
                        chunk_id = f"event_{event_id}_{hash(url + section_title + str(i))}"
                        
                        metadata = {
                            "id": chunk_id,
                            "title": section_title,
                            "category": category,
                            "topic": "event_info", 
                            "source_url": url,
                            "source_type": "web",
                            "event_id": event_id,
                            "event_name": event_name,
                            "language": "en",
                            "tags": ["event", event_id, category]
                        }
                        
                        scraped_content.append((chunk, metadata))
            
            else:
                print(f"    Failed to fetch content, using sample data")
                # Use sample content if scraping fails
                if event_id in SAMPLE_EVENT_CONTENT:
                    sample_data = SAMPLE_EVENT_CONTENT[event_id]
                    page_type = url.split('/')[-1].replace('-', '_')  # about-event -> about_event
                    
                    for key, content in sample_data.items():
                        if key in page_type or page_type in key:
                            chunks = chunk_text(content, max_chars=800)
                            category = get_page_category(url)
                            
                            for i, chunk in enumerate(chunks):
                                chunk_id = f"event_{event_id}_sample_{key}_{i}"
                                
                                metadata = {
                                    "id": chunk_id,
                                    "title": f"{event_name} - {key.title()}",
                                    "category": category,
                                    "topic": "event_info",
                                    "source_url": url,
                                    "source_type": "sample", 
                                    "event_id": event_id,
                                    "event_name": event_name,
                                    "language": "en",
                                    "tags": ["event", event_id, category, "sample"]
                                }
                                
                                scraped_content.append((chunk, metadata))
                            break
                
        except Exception as e:
            print(f"    Error processing {url}: {e}")
            continue
    
    return scraped_content


def ingest_event_content():
    """
    Scrape event content and ingest into ChromaDB.
    """
    print("Starting event content ingestion...")
    
    # Ensure directories exist
    ensure_directories()
    
    # Initialize embeddings and vector store
    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(
            collection_name=COLLECTION_EVENTS,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        print(f"Initialized ChromaDB collection: {COLLECTION_EVENTS}")
    except Exception as e:
        print(f"Error initializing ChromaDB: {e}")
        return
    
    all_docs = []
    all_metadatas = []
    total_events = 0
    
    for event_info in EVENT_PAGES:
        scraped_content = scrape_event_content(event_info)
        
        if scraped_content:
            total_events += 1
            for content, metadata in scraped_content:
                all_docs.append(content)
                all_metadatas.append(metadata)
    
    # Add all documents to the vector store
    if all_docs:
        try:
            print(f"\nAdding {len(all_docs)} documents from {total_events} events to ChromaDB...")
            vectorstore.add_texts(all_docs, metadatas=all_metadatas)
            vectorstore.persist()
            print(f"Successfully ingested content for {total_events} events ({len(all_docs)} chunks total)")
            
        except Exception as e:
            print(f"Error adding documents to ChromaDB: {e}")
    else:
        print("No documents to add")


def test_event_retrieval():
    """
    Test retrieval from the events knowledge base.
    """
    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(
            collection_name=COLLECTION_EVENTS,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        
        # Test queries
        test_queries = [
            "What is Empack Brussels about?",
            "How do I visit the logistics event in Netherlands?", 
            "Exhibition information for Security Essen",
            "Opening hours for events"
        ]
        
        for query in test_queries:
            print(f"\nTest retrieval for query: '{query}'")
            results = vectorstore.similarity_search(query, k=3)
            
            print(f"Found {len(results)} relevant documents:")
            for i, doc in enumerate(results, 1):
                print(f"\n{i}. Event: {doc.metadata.get('event_name', 'Unknown')}")
                print(f"   Title: {doc.metadata.get('title', 'Unknown')}")
                print(f"   Category: {doc.metadata.get('category', 'Unknown')}")
                print(f"   Content: {doc.page_content[:150]}...")
            
            print("-" * 50)
            
    except Exception as e:
        print(f"Error testing retrieval: {e}")


def verify_events_catalogue():
    """
    Verify the events catalogue file exists and is valid.
    """
    catalogue_path = DATA_DIR / "events_catalogue.json"
    
    if not catalogue_path.exists():
        print(f"Warning: Events catalogue not found at {catalogue_path}")
        return False
    
    try:
        with open(catalogue_path, "r", encoding="utf-8") as f:
            events = json.load(f)
        
        print(f"Events catalogue loaded successfully: {len(events)} events")
        
        # Show some sample events
        for i, event in enumerate(events[:3]):
            print(f"  {i+1}. {event['name']} - {event['city']}, {event['country']} ({event['start_date']})")
        
        if len(events) > 3:
            print(f"  ... and {len(events) - 3} more events")
            
        return True
        
    except Exception as e:
        print(f"Error loading events catalogue: {e}")
        return False


if __name__ == "__main__":
    # Verify events catalogue first
    print("Verifying events catalogue...")
    verify_events_catalogue()
    
    print("\n" + "="*50)
    
    # Run the ingestion
    ingest_event_content()
    
    # Test retrieval
    print("\n" + "="*50)
    test_event_retrieval()