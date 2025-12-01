"""
Playwright-based scraper for JavaScript-rendered content
Install: pip install playwright && playwright install
"""
import sys
import json
from pathlib import Path

# This is an example implementation - requires Playwright installation
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

from app.core.config import DATA_DIR


def scrape_with_playwright():
    """
    Example of how to scrape JavaScript-rendered content with Playwright.
    This requires: pip install playwright && playwright install
    """
    
    if not PLAYWRIGHT_AVAILABLE:
        print("❌ Playwright not installed")
        print("To install: pip install playwright && playwright install")
        return []
    
    print("🎭 Starting Playwright-based scraping...")
    
    with sync_playwright() as p:
        # Launch browser (can use 'firefox' or 'webkit' too)
        browser = p.chromium.launch(
            headless=True,  # Set to False to see the browser
            args=['--no-sandbox', '--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = context.new_page()
        
        try:
            # Navigate to events page
            print("📍 Navigating to Easyfairs events page...")
            page.goto('https://www.easyfairs.com/events/', wait_until='networkidle')
            
            # Wait for events to load
            print("⏳ Waiting for content to load...")
            page.wait_for_timeout(3000)  # Wait 3 seconds
            
            # Look for event elements
            events = []
            
            # Try different selectors for event cards/items
            selectors = [
                '.event-item',
                '.event-card', 
                '[data-event]',
                'article',
                '.card',
                '.listing-item'
            ]
            
            for selector in selectors:
                elements = page.query_selector_all(selector)
                if elements:
                    print(f"✅ Found {len(elements)} elements with selector: {selector}")
                    
                    for i, element in enumerate(elements[:10]):  # Limit to first 10
                        try:
                            # Extract event information
                            title_elem = element.query_selector('h1, h2, h3, h4, .title, [class*="title"]')
                            title = title_elem.inner_text() if title_elem else f"Event {i+1}"
                            
                            link_elem = element.query_selector('a')
                            link = link_elem.get_attribute('href') if link_elem else None
                            
                            # Extract other details
                            text = element.inner_text()
                            
                            events.append({
                                'title': title.strip(),
                                'link': link,
                                'text': text[:200] + '...' if len(text) > 200 else text
                            })
                            
                        except Exception as e:
                            print(f"⚠️ Error extracting event {i+1}: {e}")
                    
                    break  # Use first working selector
            
            if not events:
                # Try clicking "Load More" or pagination
                load_more_buttons = page.query_selector_all('button:has-text("Load"), button:has-text("More"), .pagination a')
                if load_more_buttons:
                    print("🔄 Found pagination/load more buttons, trying to click...")
                    try:
                        load_more_buttons[0].click()
                        page.wait_for_timeout(2000)
                        
                        # Try again after clicking
                        for selector in selectors:
                            elements = page.query_selector_all(selector)
                            if elements:
                                print(f"✅ After clicking: Found {len(elements)} elements")
                                break
                    except Exception as e:
                        print(f"⚠️ Error clicking load more: {e}")
            
            print(f"📊 Total events extracted: {len(events)}")
            
            return events
            
        except Exception as e:
            print(f"❌ Playwright scraping error: {e}")
            return []
        
        finally:
            browser.close()


def demonstrate_playwright_approach():
    """Demonstrate how Playwright would work for the actual scraping."""
    print("🎭 Playwright Scraping Demonstration")
    print("="*50)
    
    if PLAYWRIGHT_AVAILABLE:
        events = scrape_with_playwright()
        
        if events:
            print("\n✅ Successfully extracted events:")
            for i, event in enumerate(events, 1):
                print(f"{i:2}. {event['title']}")
                if event['link']:
                    print(f"    🔗 {event['link']}")
                    
        else:
            print("\n❌ No events found - content might be more complex")
            
    else:
        print("\n📦 Playwright Installation Required:")
        print("   pip install playwright")
        print("   playwright install")
        print("")
        print("🎭 What Playwright Would Do:")
        print("   ✅ Render JavaScript content")
        print("   ✅ Handle dynamic loading")
        print("   ✅ Simulate real browser behavior")
        print("   ✅ Wait for content to appear")
        print("   ✅ Interact with buttons/pagination")
        print("   ✅ Bypass basic anti-bot measures")


if __name__ == "__main__":
    demonstrate_playwright_approach()