"""
General knowledge ingestion using curated content (fallback for blocked scraping)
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
    CHROMA_DIR, COLLECTION_GENERAL,
    DATA_DIR, ensure_directories
)


def ingest_general_from_curated():
    """
    Ingest general Easyfairs knowledge from curated JSON file.
    This is the fallback when web scraping is blocked.
    """
    print("🏢 Starting general knowledge ingestion (curated content)...")
    
    # Ensure directories exist
    ensure_directories()
    
    # Initialize embeddings and vector store
    try:
        embeddings = get_embeddings()
        vectorstore = Chroma(
            collection_name=COLLECTION_GENERAL,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        provider_info = embeddings.get_provider_info()
        print(f"✅ Initialized ChromaDB collection: {COLLECTION_GENERAL} with {provider_info['provider']} embeddings")
    except Exception as e:
        print(f"❌ Error initializing ChromaDB: {e}")
        return
    
    # Load the curated general knowledge base
    json_file_path = DATA_DIR / "general_kb.json"
    
    if not json_file_path.exists():
        print(f"❌ Error: General KB file not found at {json_file_path}")
        return
    
    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            kb_items = json.load(f)
        print(f"📚 Loaded {len(kb_items)} general knowledge items")
    except Exception as e:
        print(f"❌ Error loading general KB file: {e}")
        return
    
    docs = []
    metadatas = []
    
    for item in kb_items:
        try:
            # Validate required fields
            required_fields = ["id", "title", "category", "topic", "tags", "content"]
            if not all(field in item for field in required_fields):
                print(f"⚠️ Skipping item with missing fields: {item.get('id', 'unknown')}")
                continue
            
            # Add content
            docs.append(item["content"])
            
            # Create metadata (convert lists to strings for ChromaDB)
            tags_string = ", ".join(item["tags"]) if isinstance(item["tags"], list) else str(item["tags"])
            
            metadatas.append({
                "id": item["id"],
                "title": item["title"],
                "category": item["category"],
                "topic": item["topic"],
                "source_url": item.get("source_url", ""),
                "source_type": item.get("source_type", "curated"),
                "language": item.get("language", "en"),
                "tags": tags_string
            })
            
        except Exception as e:
            print(f"❌ Error processing item {item.get('id', 'unknown')}: {e}")
            continue
    
    # Add all documents to the vector store
    if docs:
        try:
            print(f"📥 Adding {len(docs)} documents to ChromaDB...")
            vectorstore.add_texts(docs, metadatas=metadatas)
            vectorstore.persist()
            print(f"✅ Successfully ingested {len(docs)} general knowledge items")
            
        except Exception as e:
            print(f"❌ Error adding documents to ChromaDB: {e}")
    else:
        print("❌ No valid documents to add")


def test_general_retrieval():
    """
    Test retrieval from the general knowledge base.
    """
    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(
            collection_name=COLLECTION_GENERAL,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        
        # Test queries
        test_queries = [
            "What does Easyfairs do?",
            "Tell me about Easyfairs sustainability",
            "What career opportunities are available?",
            "What markets does Easyfairs operate in?"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Test retrieval for: '{query}'")
            results = vectorstore.similarity_search(query, k=3)
            
            print(f"📊 Found {len(results)} relevant documents:")
            for i, doc in enumerate(results, 1):
                print(f"\n  {i}. {doc.metadata.get('title', 'Unknown')}")
                print(f"     Category: {doc.metadata.get('category', 'Unknown')}")
                print(f"     Content: {doc.page_content[:120]}...")
            
            print("-" * 60)
            
    except Exception as e:
        print(f"❌ Error testing retrieval: {e}")


def show_general_kb_stats():
    """
    Show statistics about the general knowledge base.
    """
    json_file_path = DATA_DIR / "general_kb.json"
    
    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            kb_items = json.load(f)
        
        print(f"📈 General Knowledge Base Statistics:")
        print(f"📚 Total articles: {len(kb_items)}")
        
        # Analyze categories
        categories = {}
        for item in kb_items:
            category = item.get('category', 'unknown')
            categories[category] = categories.get(category, 0) + 1
        
        print(f"\n🏷️ By category:")
        for category, count in sorted(categories.items()):
            print(f"  {category}: {count} articles")
        
        # Show sample titles
        print(f"\n📋 Sample articles:")
        for i, item in enumerate(kb_items[:5]):
            print(f"  {i+1}. {item['title']} ({item['category']})")
        
        if len(kb_items) > 5:
            print(f"  ... and {len(kb_items) - 5} more articles")
            
    except Exception as e:
        print(f"❌ Error analyzing general KB: {e}")


if __name__ == "__main__":
    # Show current knowledge base
    show_general_kb_stats()
    
    print("\n" + "="*60)
    
    # Run the ingestion
    ingest_general_from_curated()
    
    # Test retrieval
    print("\n" + "="*60)
    test_general_retrieval()