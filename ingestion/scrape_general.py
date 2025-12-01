"""
General Easyfairs knowledge scraping and ingestion script
"""
import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from app.core.config import (
    CHROMA_DIR, COLLECTION_GENERAL, EMBEDDING_MODEL, 
    ensure_directories
)
from ingestion.utils import fetch_html, extract_main_content, chunk_text, clean_text


# URLs to scrape for general Easyfairs knowledge
GENERAL_URLS = [
    "https://www.easyfairs.com/",
    "https://www.easyfairs.com/who-we-are/",
    "https://www.easyfairs.com/sustainability/",
    "https://www.easyfairs.com/careers/",
    "https://www.easyfairs.com/about-us/",
    "https://www.easyfairs.com/our-markets/",
]


def categorize_content(url: str, section_title: str) -> str:
    """
    Determine the category based on URL and section title.
    
    Args:
        url: Source URL
        section_title: Title of the content section
        
    Returns:
        Category string
    """
    url_lower = url.lower()
    title_lower = section_title.lower()
    
    if "sustainability" in url_lower or "sustainability" in title_lower:
        return "sustainability"
    elif "careers" in url_lower or "career" in title_lower:
        return "careers_and_culture"
    elif "who-we-are" in url_lower or "about" in url_lower:
        return "company_overview"
    elif "markets" in url_lower or "market" in title_lower:
        return "business_model"
    else:
        return "company_overview"


def ingest_general():
    """
    Scrape general Easyfairs websites and ingest into ChromaDB.
    """
    print("Starting general knowledge ingestion...")
    
    # Ensure directories exist
    ensure_directories()
    
    # Initialize embeddings and vector store
    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(
            collection_name=COLLECTION_GENERAL,
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings
        )
        print(f"Initialized ChromaDB collection: {COLLECTION_GENERAL}")
    except Exception as e:
        print(f"Error initializing ChromaDB: {e}")
        return
    
    docs = []
    metadatas = []
    total_chunks = 0
    
    for url in GENERAL_URLS:
        print(f"\nProcessing: {url}")
        
        try:
            # Fetch and process HTML
            html = fetch_html(url)
            if not html:
                print(f"  Failed to fetch content from {url}")
                continue
                
            sections = extract_main_content(html)
            print(f"  Extracted {len(sections)} sections")
            
            for section_title, text in sections.items():
                # Clean the text
                cleaned_text = clean_text(text)
                
                if len(cleaned_text) < 100:  # Skip very short sections
                    continue
                
                # Chunk the text
                chunks = chunk_text(cleaned_text, max_chars=800)
                print(f"    Section '{section_title}': {len(chunks)} chunks")
                
                # Determine category
                category = categorize_content(url, section_title)
                
                for i, chunk in enumerate(chunks):
                    # Create unique ID
                    chunk_id = f"general_{hash(url + section_title + str(i))}"
                    
                    docs.append(chunk)
                    metadatas.append({
                        "id": chunk_id,
                        "title": section_title,
                        "category": category,
                        "topic": "general_easyfairs",
                        "source_url": url,
                        "source_type": "web",
                        "language": "en",
                        "tags": ["general", "easyfairs", category]
                    })
                    total_chunks += 1
                    
        except Exception as e:
            print(f"  Error processing {url}: {e}")
            continue
    
    # Add all documents to the vector store
    if docs:
        try:
            print(f"\nAdding {len(docs)} documents to ChromaDB...")
            vectorstore.add_texts(docs, metadatas=metadatas)
            vectorstore.persist()
            print(f"Successfully ingested {total_chunks} chunks from {len(GENERAL_URLS)} URLs")
            
        except Exception as e:
            print(f"Error adding documents to ChromaDB: {e}")
    else:
        print("No documents to add")


def test_retrieval():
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
        
        # Test query
        test_query = "What does Easyfairs do?"
        results = vectorstore.similarity_search(test_query, k=3)
        
        print(f"\nTest retrieval for query: '{test_query}'")
        print(f"Found {len(results)} relevant documents:")
        
        for i, doc in enumerate(results, 1):
            print(f"\n{i}. {doc.metadata.get('title', 'Unknown')}")
            print(f"   Category: {doc.metadata.get('category', 'Unknown')}")
            print(f"   Source: {doc.metadata.get('source_url', 'Unknown')}")
            print(f"   Content: {doc.page_content[:200]}...")
            
    except Exception as e:
        print(f"Error testing retrieval: {e}")


if __name__ == "__main__":
    # Run the ingestion
    ingest_general()
    
    # Test retrieval
    print("\n" + "="*50)
    test_retrieval()