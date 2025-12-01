"""
Retrieval layer for EasyGPT POC using ChromaDB and events catalogue
"""
import json
from datetime import datetime, timedelta, date
from typing import List, Optional, Dict, Any, Union
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document

from app.core.config import (
    CHROMA_DIR, COLLECTION_GENERAL, COLLECTION_EXHIBITOR,
    COLLECTION_EVENTS, EMBEDDING_MODEL, DATA_DIR, EVENTS_NEAR_ME_MONTHS
)


# Initialize embeddings (will be used by all collections)
try:
    from app.core.embeddings import get_embeddings
    embeddings = get_embeddings()
    print(f"✅ EMBEDDINGS: Initialized with provider: {embeddings.provider_name}")
except Exception as e:
    print(f"❌ EMBEDDINGS: Could not initialize embeddings: {e}")
    embeddings = None

# Initialize ChromaDB collections
def _init_vectorstore(collection_name: str):
    """Initialize a ChromaDB vector store for the given collection."""
    if embeddings is None:
        return None
    
    try:
        return Chroma(
            collection_name=collection_name,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
    except Exception as e:
        print(f"Warning: Could not initialize {collection_name} collection: {e}")
        return None

# Vector stores for each collection
general_store = _init_vectorstore(COLLECTION_GENERAL)
exhibitor_store = _init_vectorstore(COLLECTION_EXHIBITOR) 
events_store = _init_vectorstore(COLLECTION_EVENTS)

# Load events catalogue on module import
EVENTS_CATALOGUE = []
try:
    events_file = DATA_DIR / "events_catalogue.json"
    if events_file.exists():
        with open(events_file, "r", encoding="utf-8") as f:
            EVENTS_CATALOGUE = json.load(f)
        print(f"Loaded events catalogue: {len(EVENTS_CATALOGUE)} events")
    else:
        print(f"Warning: Events catalogue not found at {events_file}")
except Exception as e:
    print(f"Error loading events catalogue: {e}")


def retrieve_general(query: str, k: int = 5) -> List[Document]:
    """
    Retrieve relevant documents from general Easyfairs knowledge base.
    
    Args:
        query: Search query
        k: Number of documents to retrieve
        
    Returns:
        List of relevant documents
    """
    print(f"📚 GENERAL RETRIEVAL: Query='{query}', k={k}")
    
    if general_store is None:
        print("❌ GENERAL RETRIEVAL: Knowledge base not available")
        return []
    
    try:
        # Attempt similarity search with scores
        try:
            results_with_scores = general_store.similarity_search_with_score(query, k=k)
            documents = [doc for doc, score in results_with_scores]
            
            print(f"✅ GENERAL RETRIEVAL: Found {len(documents)} documents with scores")
            for i, (doc, score) in enumerate(results_with_scores, 1):
                title = doc.metadata.get('title', 'Unknown')
                category = doc.metadata.get('category', 'Unknown')
                content_preview = doc.page_content[:100].replace('\n', ' ')
                print(f"  {i}. Score: {score:.4f} | {title} ({category})")
                print(f"     Preview: {content_preview}...")
                
        except Exception:
            # Fallback to regular similarity search
            documents = general_store.similarity_search(query, k=k)
            
            print(f"✅ GENERAL RETRIEVAL: Found {len(documents)} documents (no scores)")
            for i, doc in enumerate(documents, 1):
                title = doc.metadata.get('title', 'Unknown')
                category = doc.metadata.get('category', 'Unknown')
                content_preview = doc.page_content[:100].replace('\n', ' ')
                print(f"  {i}. {title} ({category})")
                print(f"     Preview: {content_preview}...")
        
        return documents
        
    except Exception as e:
        print(f"❌ GENERAL RETRIEVAL: Error - {e}")
        return []


def retrieve_exhibitor(query: str, k: int = 5) -> List[Document]:
    """
    Retrieve relevant documents from exhibitor knowledge base.
    
    Args:
        query: Search query
        k: Number of documents to retrieve
        
    Returns:
        List of relevant documents
    """
    print(f"🎪 EXHIBITOR RETRIEVAL: Query='{query}', k={k}")
    
    if exhibitor_store is None:
        print("❌ EXHIBITOR RETRIEVAL: Knowledge base not available")
        return []
    
    try:
        # Attempt similarity search with scores
        try:
            results_with_scores = exhibitor_store.similarity_search_with_score(query, k=k)
            documents = [doc for doc, score in results_with_scores]
            
            print(f"✅ EXHIBITOR RETRIEVAL: Found {len(documents)} documents with scores")
            for i, (doc, score) in enumerate(results_with_scores, 1):
                title = doc.metadata.get('title', 'Unknown')
                topic = doc.metadata.get('topic', 'Unknown')
                tags = doc.metadata.get('tags', [])
                content_preview = doc.page_content[:100].replace('\n', ' ')
                print(f"  {i}. Score: {score:.4f} | {title} ({topic})")
                print(f"     Tags: {tags}")
                print(f"     Preview: {content_preview}...")
                
        except Exception:
            # Fallback to regular similarity search
            documents = exhibitor_store.similarity_search(query, k=k)
            
            print(f"✅ EXHIBITOR RETRIEVAL: Found {len(documents)} documents (no scores)")
            for i, doc in enumerate(documents, 1):
                title = doc.metadata.get('title', 'Unknown')
                topic = doc.metadata.get('topic', 'Unknown')
                tags = doc.metadata.get('tags', [])
                content_preview = doc.page_content[:100].replace('\n', ' ')
                print(f"  {i}. {title} ({topic})")
                print(f"     Tags: {tags}")
                print(f"     Preview: {content_preview}...")
        
        return documents
        
    except Exception as e:
        print(f"❌ EXHIBITOR RETRIEVAL: Error - {e}")
        return []


def retrieve_event_content(query: str, event_id: str, k: int = 5) -> List[Document]:
    """
    Retrieve relevant documents from event content, filtered by event ID.
    
    Args:
        query: Search query
        event_id: Event identifier to filter by
        k: Number of documents to retrieve
        
    Returns:
        List of relevant documents for the specific event
    """
    print(f"🎯 EVENT CONTENT RETRIEVAL: Query='{query}', Event='{event_id}', k={k}")
    
    if events_store is None:
        print("❌ EVENT CONTENT RETRIEVAL: Knowledge base not available")
        return []
    
    try:
        # Use metadata filter to restrict to specific event
        filter_criteria = {"event_id": event_id}
        print(f"🔍 EVENT CONTENT RETRIEVAL: Applying filter {filter_criteria}")
        
        # Attempt similarity search with scores and filter
        try:
            results_with_scores = events_store.similarity_search_with_score(
                query, k=k, filter=filter_criteria
            )
            documents = [doc for doc, score in results_with_scores]
            
            if documents:
                print(f"✅ EVENT CONTENT RETRIEVAL: Found {len(documents)} documents with scores")
                for i, (doc, score) in enumerate(results_with_scores, 1):
                    title = doc.metadata.get('title', 'Unknown')
                    category = doc.metadata.get('category', 'Unknown')
                    event_name = doc.metadata.get('event_name', 'Unknown')
                    content_preview = doc.page_content[:100].replace('\n', ' ')
                    print(f"  {i}. Score: {score:.4f} | {title} ({category})")
                    print(f"     Event: {event_name}")
                    print(f"     Preview: {content_preview}...")
            else:
                print(f"⚠️ EVENT CONTENT RETRIEVAL: No documents found for event ID '{event_id}'")
                print(f"   This is expected if no content has been ingested for this event")
                
        except Exception:
            # Fallback to regular search
            documents = events_store.similarity_search(query, k=k, filter=filter_criteria)
            
            if documents:
                print(f"✅ EVENT CONTENT RETRIEVAL: Found {len(documents)} documents (no scores)")
                for i, doc in enumerate(documents, 1):
                    title = doc.metadata.get('title', 'Unknown')
                    category = doc.metadata.get('category', 'Unknown')
                    event_name = doc.metadata.get('event_name', 'Unknown')
                    content_preview = doc.page_content[:100].replace('\n', ' ')
                    print(f"  {i}. {title} ({category})")
                    print(f"     Event: {event_name}")
                    print(f"     Preview: {content_preview}...")
            else:
                print(f"⚠️ EVENT CONTENT RETRIEVAL: No documents found for event ID '{event_id}'")
        
        return documents
        
    except Exception as e:
        print(f"❌ EVENT CONTENT RETRIEVAL: Error - {e}")
        return []


def find_events_near_me(
    country: Optional[str] = None,
    city: Optional[str] = None,
    today: Optional[date] = None,
    start_date: Optional[Union[date, str]] = None,
    end_date: Optional[Union[date, str]] = None,
    sector: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Find events near the user within the configured time window.
    
    Args:
        country: Country name to filter by (case-insensitive)
        city: City name to filter by (case-insensitive)
        today: Reference date (defaults to current date)
        start_date: Optional explicit start date for filtering
        end_date: Optional explicit end date for filtering
        sector: Industry sector to filter by (case-insensitive partial match)
        
    Returns:
        List of matching events within the time window
    """
    print(f"🔍 FIND_EVENTS_NEAR_ME: country={country}, city={city}, sector={sector}")
    print(f"🔍 FIND_EVENTS_NEAR_ME: start_date={start_date}, end_date={end_date}")
    
    if today is None:
        today = datetime.utcnow().date()

    # Normalise optional explicit date range
    explicit_start: Optional[date] = None
    explicit_end: Optional[date] = None

    if isinstance(start_date, str):
        explicit_start = datetime.fromisoformat(start_date).date()
    elif isinstance(start_date, date):
        explicit_start = start_date

    if isinstance(end_date, str):
        explicit_end = datetime.fromisoformat(end_date).date()
    elif isinstance(end_date, date):
        explicit_end = end_date

    # Calculate default cutoff date if no explicit range is provided
    # Use 12 months instead of 3 for more flexibility
    default_months = 12
    cutoff = today + timedelta(days=default_months * 30)
    
    results = []
    
    for event in EVENTS_CATALOGUE:
        try:
            # Parse event start date
            event_start = datetime.fromisoformat(event["start_date"]).date()

            # If explicit range provided, use that instead of the rolling window
            if explicit_start and explicit_end:
                if not (explicit_start <= event_start <= explicit_end):
                    continue
            else:
                # Check if event is within default time window (12 months ahead)
                # Only filter out past events
                if event_start < today:
                    continue
                # For future events, use 12-month window
                if event_start > cutoff:
                    continue
            
            # Apply country filter (case-insensitive)
            if country and event["country"].lower() != country.lower():
                continue
                
            # Apply city filter (case-insensitive)
            if city and event["city"].lower() != city.lower():
                continue
            
            # Apply sector filter (case-insensitive partial match)
            if sector:
                event_sector_lower = event["sector"].lower()
                sector_lower = sector.lower()
                # Check if sector keyword appears in event sector
                if sector_lower not in event_sector_lower:
                    print(f"  ❌ FILTER OUT: {event['name']} - sector '{event['sector']}' doesn't match '{sector}'")
                    continue
                else:
                    print(f"  ✅ MATCH: {event['name']} - sector '{event['sector']}' matches '{sector}'")
            
            results.append(event)
            
        except Exception as e:
            print(f"Error processing event {event.get('event_id', 'unknown')}: {e}")
            continue
    
    # Sort by start date
    results.sort(key=lambda x: x["start_date"])
    
    return results


def find_event_by_name(event_name: str) -> Optional[Dict[str, Any]]:
    """
    Find an event by name (case-insensitive partial matching).
    
    Args:
        event_name: Name or partial name of the event
        
    Returns:
        Event dictionary if found, None otherwise
    """
    event_name_lower = event_name.lower()
    
    for event in EVENTS_CATALOGUE:
        if event_name_lower in event["name"].lower():
            return event
    
    return None


def get_all_countries() -> List[str]:
    """Get list of all countries with events."""
    return sorted(set(event["country"] for event in EVENTS_CATALOGUE))


def get_all_sectors() -> List[str]:
    """Get list of all event sectors."""
    return sorted(set(event["sector"] for event in EVENTS_CATALOGUE))


def get_events_by_sector(sector: str) -> List[Dict[str, Any]]:
    """Get all events in a specific sector."""
    sector_lower = sector.lower()
    return [
        event for event in EVENTS_CATALOGUE 
        if sector_lower in event["sector"].lower()
    ]


def get_collection_stats() -> Dict[str, Any]:
    """
    Get statistics about all vector store collections.
    
    Returns:
        Dictionary with collection statistics
    """
    stats = {
        "general": {"available": general_store is not None, "count": 0},
        "exhibitor": {"available": exhibitor_store is not None, "count": 0},
        "events": {"available": events_store is not None, "count": 0},
        "events_catalogue": {"available": bool(EVENTS_CATALOGUE), "count": len(EVENTS_CATALOGUE)}
    }
    
    # Get document counts for each collection
    for name, store in [
        ("general", general_store),
        ("exhibitor", exhibitor_store), 
        ("events", events_store)
    ]:
        if store is not None:
            try:
                # Get collection info
                collection_data = store.get()
                stats[name]["count"] = len(collection_data["ids"])
            except Exception as e:
                print(f"Error getting stats for {name}: {e}")
    
    return stats


def verify_collections():
    """Verify that all collections are properly initialized."""
    print("🔍 Verifying ChromaDB Collections")
    print("="*40)
    
    stats = get_collection_stats()
    
    for collection_name, info in stats.items():
        status = "✅" if info["available"] else "❌"
        count = info["count"]
        print(f"{status} {collection_name}: {'Available' if info['available'] else 'Not available'} ({count} items)")
    
    # Summary
    available_collections = sum(1 for info in stats.values() if info["available"])
    total_collections = len(stats)
    
    print(f"\nSummary: {available_collections}/{total_collections} collections available")
    
    if available_collections == total_collections:
        print("🎉 All collections ready for retrieval!")
    else:
        print("⚠️ Some collections unavailable - check OpenAI API key")
    
    return stats


if __name__ == "__main__":
    # Test the retrieval module
    print("🧪 Testing Retrieval Module")
    print("="*40)
    
    # Test collection verification
    verify_collections()
    
    print(f"\n🌍 Events Catalogue Info:")
    print(f"Countries: {len(get_all_countries())}")
    print(f"Sectors: {len(get_all_sectors())}")
    
    # Test events near me
    print(f"\n🔍 Testing 'events near me':")
    belgium_events = find_events_near_me(country="Belgium")
    print(f"Events in Belgium: {len(belgium_events)}")
    
    for event in belgium_events[:3]:
        print(f"  - {event['name']} ({event['start_date']})")
    
    # Test event lookup by name
    print(f"\n🔍 Testing event name lookup:")
    empack_event = find_event_by_name("Empack")
    if empack_event:
        print(f"Found: {empack_event['name']} - {empack_event['city']}")
    else:
        print("No event found")