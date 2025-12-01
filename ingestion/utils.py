"""
Utilities for web scraping and text processing for EasyGPT POC
"""
import requests
import time
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
from app.core.config import REQUEST_TIMEOUT, MAX_RETRIES, DEFAULT_CHUNK_SIZE


def fetch_html(url: str) -> str:
    """
    Fetch HTML content from a URL with retry logic.
    
    Args:
        url: The URL to fetch
        
    Returns:
        HTML content as string
        
    Raises:
        requests.RequestException: If all retry attempts fail
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.text
            
        except requests.RequestException as e:
            print(f"Attempt {attempt + 1} failed for {url}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                raise
    
    return ""


def extract_main_content(html: str) -> Dict[str, str]:
    """
    Extract main content from HTML, organized by sections.
    
    Args:
        html: Raw HTML content
        
    Returns:
        Dictionary mapping section titles to their text content
    """
    soup = BeautifulSoup(html, 'html.parser')
    
    # Remove unwanted elements
    unwanted_tags = ['script', 'style', 'nav', 'footer', 'header', 'aside']
    for tag in unwanted_tags:
        for element in soup.find_all(tag):
            element.decompose()
    
    # Remove cookie banners and other common unwanted elements
    unwanted_classes = ['cookie', 'banner', 'popup', 'modal', 'advertisement', 'ads']
    for class_name in unwanted_classes:
        for element in soup.find_all(class_=lambda x: x and any(unwanted in x.lower() for unwanted in unwanted_classes)):
            element.decompose()
    
    sections = {}
    current_section = "Introduction"
    current_text = []
    
    # Find all headings and associated content
    for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'div', 'article', 'section']):
        if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            # Save previous section if it has content
            if current_text:
                sections[current_section] = ' '.join(current_text).strip()
                current_text = []
            
            # Start new section
            current_section = element.get_text().strip()
            if not current_section:
                current_section = "Untitled Section"
                
        else:
            # Add text content to current section
            text = element.get_text().strip()
            if text and len(text) > 10:  # Ignore very short text snippets
                current_text.append(text)
    
    # Don't forget the last section
    if current_text:
        sections[current_section] = ' '.join(current_text).strip()
    
    # Clean up sections - remove empty ones and very short ones
    cleaned_sections = {}
    for title, content in sections.items():
        if content and len(content) > 50:  # Minimum content length
            cleaned_sections[title] = content
    
    return cleaned_sections


def chunk_text(text: str, max_chars: int = DEFAULT_CHUNK_SIZE) -> List[str]:
    """
    Split text into chunks of approximately max_chars length.
    Tries to break at sentence boundaries when possible.
    
    Args:
        text: Text to chunk
        max_chars: Maximum characters per chunk
        
    Returns:
        List of text chunks
    """
    if len(text) <= max_chars:
        return [text]
    
    chunks = []
    current_chunk = ""
    
    # Split by sentences first
    sentences = text.split('. ')
    
    for sentence in sentences:
        # Add period back except for the last sentence
        if not sentence.endswith('.') and sentences.index(sentence) < len(sentences) - 1:
            sentence += '.'
        
        # If adding this sentence would exceed max_chars, save current chunk
        if len(current_chunk) + len(sentence) + 1 > max_chars:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                # Sentence itself is too long, split by words
                words = sentence.split()
                current_word_chunk = ""
                for word in words:
                    if len(current_word_chunk) + len(word) + 1 > max_chars:
                        if current_word_chunk:
                            chunks.append(current_word_chunk.strip())
                            current_word_chunk = word
                        else:
                            # Word itself is too long, just add it
                            chunks.append(word)
                    else:
                        current_word_chunk += " " + word if current_word_chunk else word
                
                if current_word_chunk:
                    current_chunk = current_word_chunk
        else:
            current_chunk += " " + sentence if current_chunk else sentence
    
    # Add the last chunk
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


def clean_text(text: str) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text content
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove common unwanted patterns
    unwanted_patterns = [
        'Cookie Policy', 'Privacy Policy', 'Terms of Service',
        'Accept Cookies', 'Manage Cookies', '© 2023', '© 2024'
    ]
    
    for pattern in unwanted_patterns:
        text = text.replace(pattern, '')
    
    return text.strip()


if __name__ == "__main__":
    # Test the utilities
    test_url = "https://www.easyfairs.com/"
    try:
        html = fetch_html(test_url)
        sections = extract_main_content(html)
        
        print(f"Extracted {len(sections)} sections:")
        for title, content in sections.items():
            print(f"- {title}: {len(content)} characters")
            chunks = chunk_text(content)
            print(f"  Chunked into {len(chunks)} pieces")
            
    except Exception as e:
        print(f"Test failed: {e}")