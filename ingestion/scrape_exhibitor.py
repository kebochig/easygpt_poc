"""
Exhibitor knowledge ingestion script for EasyGPT POC
"""
import sys
import os
import json
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

from langchain_community.vectorstores import Chroma
from app.core.embeddings import get_embeddings
from app.core.config import (
    CHROMA_DIR, COLLECTION_EXHIBITOR,
    DATA_DIR, ensure_directories
)


def ingest_exhibitor_from_json():
    """
    Ingest exhibitor knowledge from curated JSON file into ChromaDB.
    """
    print("Starting exhibitor knowledge ingestion...")
    
    # Ensure directories exist
    ensure_directories()
    
    # Initialize embeddings and vector store
    try:
        embeddings = get_embeddings()
        vectorstore = Chroma(
            collection_name=COLLECTION_EXHIBITOR,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        provider_info = embeddings.get_provider_info()
        print(f"✅ Initialized ChromaDB collection: {COLLECTION_EXHIBITOR} with {provider_info['provider']} embeddings")
    except Exception as e:
        print(f"❌ Error initializing ChromaDB: {e}")
        return
    
    # Load the curated exhibitor knowledge base
    json_file_path = DATA_DIR / "exhibitor_kb.json"
    
    if not json_file_path.exists():
        print(f"Error: Exhibitor KB file not found at {json_file_path}")
        return
    
    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            kb_items = json.load(f)
        print(f"Loaded {len(kb_items)} exhibitor knowledge items")
    except Exception as e:
        print(f"Error loading exhibitor KB file: {e}")
        return
    
    docs = []
    metadatas = []
    
    for item in kb_items:
        try:
            # Validate required fields
            if not all(field in item for field in ["id", "title", "topic", "tags", "content"]):
                print(f"Skipping item with missing required fields: {item.get('id', 'unknown')}")
                continue
            
            # Add content
            docs.append(item["content"])
            
            # Create metadata (convert lists to strings for ChromaDB)
            tags_string = ", ".join(item["tags"]) if isinstance(item["tags"], list) else str(item["tags"])
            
            metadatas.append({
                "id": item["id"],
                "title": item["title"],
                "category": "exhibitor_knowledge",
                "topic": item["topic"],
                "tags": tags_string,
                "source_url": "",
                "source_type": "curated",
                "language": "en"
            })
            
        except Exception as e:
            print(f"Error processing item {item.get('id', 'unknown')}: {e}")
            continue
    
    # Add all documents to the vector store
    if docs:
        try:
            print(f"Adding {len(docs)} documents to ChromaDB...")
            vectorstore.add_texts(docs, metadatas=metadatas)
            vectorstore.persist()
            print(f"Successfully ingested {len(docs)} exhibitor knowledge items")
            
        except Exception as e:
            print(f"Error adding documents to ChromaDB: {e}")
    else:
        print("No valid documents to add")


def ingest_exhibitor_web_content():
    """
    Optionally scrape additional exhibitor web pages.
    This can be expanded later to include web-scraped content.
    """
    print("Web content ingestion for exhibitors not yet implemented")
    print("This function can be expanded to scrape additional exhibitor-related web pages")
    
    # Example URLs that could be scraped:
    exhibitor_urls = [
        "https://www.easyfairs.com/exhibitors/",
        "https://www.easyfairs.com/why-exhibit/",
        # Add more exhibitor-related URLs as needed
    ]
    
    # Implementation would be similar to scrape_general.py
    # but focused on exhibitor-specific content


def test_exhibitor_retrieval():
    """
    Test retrieval from the exhibitor knowledge base.
    """
    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(
            collection_name=COLLECTION_EXHIBITOR,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        
        # Test queries
        test_queries = [
            "What are the benefits of exhibiting?",
            "What is included in a stand package?",
            "How to measure ROI from trade shows?",
            "Lead generation at exhibitions"
        ]
        
        for query in test_queries:
            print(f"\nTest retrieval for query: '{query}'")
            results = vectorstore.similarity_search(query, k=3)
            
            print(f"Found {len(results)} relevant documents:")
            for i, doc in enumerate(results, 1):
                print(f"\n{i}. {doc.metadata.get('title', 'Unknown')}")
                print(f"   Topic: {doc.metadata.get('topic', 'Unknown')}")
                print(f"   Tags: {doc.metadata.get('tags', [])}")
                print(f"   Content: {doc.page_content[:150]}...")
            
            print("-" * 50)
            
    except Exception as e:
        print(f"Error testing retrieval: {e}")


def get_collection_stats():
    """
    Get statistics about the exhibitor knowledge collection.
    """
    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(
            collection_name=COLLECTION_EXHIBITOR,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        
        # Get all documents to analyze
        all_docs = vectorstore.get()
        
        print(f"Collection Statistics for {COLLECTION_EXHIBITOR}:")
        print(f"Total documents: {len(all_docs['ids'])}")
        
        # Analyze topics
        topics = {}
        for metadata in all_docs['metadatas']:
            topic = metadata.get('topic', 'unknown')
            topics[topic] = topics.get(topic, 0) + 1
        
        print("\nBy topic:")
        for topic, count in sorted(topics.items()):
            print(f"  {topic}: {count} documents")
        
        # Analyze tags
        all_tags = []
        for metadata in all_docs['metadatas']:
            tags = metadata.get('tags', [])
            if isinstance(tags, list):
                all_tags.extend(tags)
        
        tag_counts = {}
        for tag in all_tags:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        print("\nTop tags:")
        for tag, count in sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {tag}: {count}")
            
    except Exception as e:
        print(f"Error getting collection stats: {e}")


if __name__ == "__main__":
    # Run the ingestion
    ingest_exhibitor_from_json()
    
    # Get statistics
    print("\n" + "="*50)
    get_collection_stats()
    
    # Test retrieval
    print("\n" + "="*50)
    test_exhibitor_retrieval()