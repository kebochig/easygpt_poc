"""
Detailed page analysis to understand why events aren't being found
"""
import sys
import json
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

from app.core.config import DATA_DIR


def analyze_events_page():
    """Deep analysis of the Easyfairs events page."""
    
    if not PLAYWRIGHT_AVAILABLE:
        print("❌ Playwright not available")
        return
    
    print("🔍 Detailed Events Page Analysis")
    print("="*50)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Set to False to see what's happening
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = context.new_page()
        
        # Enable console logging
        page.on("console", lambda msg: print(f"🖥️  Console: {msg.text}"))
        page.on("response", lambda response: print(f"🌐 Response: {response.status} - {response.url}"))
        
        try:
            print("\n📍 Step 1: Loading homepage...")
            page.goto('https://www.easyfairs.com/', wait_until='networkidle', timeout=10000)
            print(f"✅ Homepage loaded: {page.title()}")
            
            print("\n📍 Step 2: Looking for events navigation...")
            # Look for events navigation link
            events_links = page.query_selector_all('a[href*="event"], nav a, .menu a')
            
            print(f"🔗 Found {len(events_links)} potential navigation links:")
            for i, link in enumerate(events_links[:10]):
                try:
                    href = link.get_attribute('href')
                    text = link.inner_text()
                    if href and ('event' in href.lower() or 'event' in text.lower()):
                        print(f"  {i+1}. {text.strip()[:50]} → {href}")
                except Exception as e:
                    print(f"  Error reading link {i+1}: {e}")
            
            print("\n📍 Step 3: Navigating to events page...")
            page.goto('https://www.easyfairs.com/events/', wait_until='networkidle', timeout=10000)
            print(f"✅ Events page loaded: {page.title()}")
            
            # Take a screenshot for debugging
            screenshot_path = DATA_DIR / "events_page_screenshot.png"
            page.screenshot(path=str(screenshot_path))
            print(f"📸 Screenshot saved: {screenshot_path}")
            
            print("\n📍 Step 4: Analyzing page content...")
            
            # Get page source
            html_content = page.content()
            print(f"📄 Page HTML length: {len(html_content)} characters")
            
            # Save full HTML for analysis
            html_path = DATA_DIR / "events_page.html"
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"💾 HTML saved: {html_path}")
            
            # Look for any event indicators in the content
            event_keywords = [
                'event', 'exhibition', 'fair', 'show', 'conference',
                'empack', 'logistica', 'security', 'cleaning'
            ]
            
            keyword_counts = {}
            content_lower = html_content.lower()
            for keyword in event_keywords:
                count = content_lower.count(keyword)
                if count > 0:
                    keyword_counts[keyword] = count
            
            print(f"\n📊 Keyword analysis:")
            for keyword, count in sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  '{keyword}': {count} occurrences")
            
            print("\n📍 Step 5: Looking for dynamic content...")
            
            # Wait for potential AJAX calls
            page.wait_for_timeout(5000)
            
            # Look for loading indicators
            loading_elements = page.query_selector_all('.loading, .spinner, [class*="load"]')
            print(f"⏳ Found {len(loading_elements)} loading indicators")
            
            # Check if content has changed
            new_html = page.content()
            if len(new_html) != len(html_content):
                print(f"🔄 Page content changed from {len(html_content)} to {len(new_html)} chars")
            else:
                print("📋 No dynamic content changes detected")
            
            print("\n📍 Step 6: Checking network requests...")
            
            # Try to trigger events loading with various actions
            try:
                # Scroll down
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(2000)
                
                # Look for buttons that might load events
                buttons = page.query_selector_all('button, .btn, [role="button"]')
                print(f"🔘 Found {len(buttons)} buttons")
                
                for i, button in enumerate(buttons[:5]):
                    try:
                        text = button.inner_text().strip()
                        if text and ('load' in text.lower() or 'more' in text.lower() or 'event' in text.lower()):
                            print(f"  Button {i+1}: '{text}' - attempting click...")
                            button.click()
                            page.wait_for_timeout(2000)
                            break
                    except Exception as e:
                        print(f"  Error clicking button {i+1}: {e}")
                        
            except Exception as e:
                print(f"⚠️ Error during interaction: {e}")
            
            print("\n📍 Step 7: Final content analysis...")
            
            # Look for any event-related elements one more time
            potential_event_selectors = [
                'article', 'div[class*="event"]', 'div[class*="card"]',
                'div[class*="item"]', 'div[class*="listing"]', '.row > div',
                '[data-event]', '[data-id]'
            ]
            
            total_elements = 0
            for selector in potential_event_selectors:
                elements = page.query_selector_all(selector)
                if elements:
                    print(f"  {selector}: {len(elements)} elements")
                    total_elements += len(elements)
            
            print(f"\n📊 Summary:")
            print(f"  Total potential elements: {total_elements}")
            print(f"  Page appears to be: {'dynamic' if keyword_counts else 'static'}")
            
            if not keyword_counts:
                print(f"\n❌ No event-related content found")
                print("\n💡 Possible reasons:")
                print("  1. Events are loaded via authenticated API")
                print("  2. Content is geo-restricted")
                print("  3. Requires specific user permissions")
                print("  4. Uses advanced anti-automation detection")
                print("  5. Events section might be temporarily unavailable")
            
            # Keep browser open for manual inspection
            print(f"\n⏸️  Browser will stay open for 30 seconds for manual inspection...")
            page.wait_for_timeout(30000)
            
        except Exception as e:
            print(f"❌ Analysis failed: {e}")
            
        finally:
            browser.close()


if __name__ == "__main__":
    analyze_events_page()