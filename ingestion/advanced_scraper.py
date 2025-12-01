"""
Advanced web scraper with anti-bot evasion techniques
"""
import sys
import os
import json
import time
import random
from pathlib import Path
from typing import List, Dict, Optional

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

import requests
from bs4 import BeautifulSoup
from app.core.config import DATA_DIR, ensure_directories


class AdvancedScraper:
    """Advanced web scraper with anti-detection capabilities."""
    
    def __init__(self):
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Configure session with realistic browser headers and settings."""
        
        # Rotate through different user agents
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0'
        ]
        
        headers = {
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
        }
        
        self.session.headers.update(headers)
    
    def fetch_with_retry(self, url: str, max_retries: int = 3, delay_range: tuple = (1, 3)) -> Optional[str]:
        """Fetch URL with retry logic and random delays."""
        
        for attempt in range(max_retries):
            try:
                # Random delay between requests
                if attempt > 0:
                    delay = random.uniform(*delay_range)
                    print(f"  Waiting {delay:.1f}s before retry {attempt + 1}...")
                    time.sleep(delay)
                
                # Rotate user agent for each attempt
                self.setup_session()
                
                print(f"  Attempt {attempt + 1}: Fetching {url}")
                
                response = self.session.get(url, timeout=30, allow_redirects=True)
                
                if response.status_code == 200:
                    print(f"  ✅ Success (200 OK)")
                    return response.text
                elif response.status_code == 403:
                    print(f"  🚫 Blocked (403 Forbidden)")
                    continue
                elif response.status_code == 429:
                    print(f"  ⏰ Rate limited (429 Too Many Requests)")
                    time.sleep(random.uniform(5, 10))  # Longer delay for rate limiting
                    continue
                else:
                    print(f"  ⚠️ Unexpected status: {response.status_code}")
                    continue
                    
            except requests.exceptions.Timeout:
                print(f"  ⏰ Timeout on attempt {attempt + 1}")
                continue
            except requests.exceptions.ConnectionError:
                print(f"  🔌 Connection error on attempt {attempt + 1}")
                continue
            except Exception as e:
                print(f"  ❌ Error on attempt {attempt + 1}: {e}")
                continue
        
        print(f"  ❌ All {max_retries} attempts failed")
        return None
    
    def try_alternative_endpoints(self, base_url: str) -> List[str]:
        """Try different URL variations to find working endpoints."""
        
        variations = [
            f"{base_url.rstrip('/')}/",
            f"{base_url.rstrip('/')}/events/",
            f"{base_url.rstrip('/')}/events/upcoming/",
            f"{base_url.rstrip('/')}/events/list/",
            f"{base_url.rstrip('/')}/en/events/",
            f"{base_url.rstrip('/')}/en/events/upcoming/",
            # Add sitemap as fallback
            f"{base_url.rstrip('/')}/sitemap.xml",
            f"{base_url.rstrip('/')}/robots.txt"
        ]
        
        successful_urls = []
        
        for url in variations:
            print(f"\n🔍 Trying: {url}")
            content = self.fetch_with_retry(url, max_retries=2, delay_range=(0.5, 1.5))
            
            if content:
                if len(content) > 1000:  # Assume meaningful content
                    successful_urls.append(url)
                    print(f"  📄 Found content ({len(content)} chars)")
                else:
                    print(f"  📄 Minimal content ({len(content)} chars)")
            
        return successful_urls


def try_scrape_easyfairs_events():
    """
    Attempt to scrape Easyfairs events using advanced techniques.
    """
    print("🔍 Advanced Easyfairs Events Scraping")
    print("="*50)
    
    scraper = AdvancedScraper()
    
    # Try multiple base URLs
    base_urls = [
        "https://www.easyfairs.com",
        "https://easyfairs.com",
    ]
    
    all_successful_urls = []
    
    for base_url in base_urls:
        print(f"\n🌐 Testing base URL: {base_url}")
        successful_urls = scraper.try_alternative_endpoints(base_url)
        all_successful_urls.extend(successful_urls)
        
        if successful_urls:
            print(f"✅ Found {len(successful_urls)} working endpoints")
        else:
            print("❌ No working endpoints found")
    
    if all_successful_urls:
        print(f"\n🎉 Success! Found {len(all_successful_urls)} working URLs:")
        for url in all_successful_urls:
            print(f"  📍 {url}")
        
        # Try to fetch and analyze the first successful URL
        print(f"\n📊 Analyzing content from: {all_successful_urls[0]}")
        content = scraper.fetch_with_retry(all_successful_urls[0])
        
        if content:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Look for event-related content
            event_indicators = ['event', 'exhibition', 'fair', 'show']
            potential_events = []
            
            # Check for links with event-related keywords
            links = soup.find_all('a', href=True)
            for link in links:
                href = link.get('href', '').lower()
                text = link.get_text().lower()
                
                if any(indicator in href or indicator in text for indicator in event_indicators):
                    potential_events.append({
                        'url': href,
                        'text': link.get_text().strip()[:100]
                    })
            
            print(f"\n📅 Found {len(potential_events)} potential event links")
            
            # Show sample events
            for i, event in enumerate(potential_events[:10]):
                print(f"  {i+1:2}. {event['text']}")
                print(f"      URL: {event['url']}")
            
            if len(potential_events) > 10:
                print(f"      ... and {len(potential_events) - 10} more")
        
        return True
    else:
        print("\n❌ No accessible endpoints found")
        print("\n🔧 Possible solutions:")
        print("  1. Use Playwright/Selenium for JavaScript rendering")
        print("  2. Use proxy/VPN to change IP address")
        print("  3. Use CAPTCHA solving service")
        print("  4. Contact Easyfairs for API access")
        print("  5. Use the pre-generated 30-event catalogue")
        
        return False


def suggest_alternative_approaches():
    """Suggest alternative approaches for getting event data."""
    
    print("\n🔄 Alternative Approaches for Event Data:")
    print("="*50)
    
    alternatives = [
        {
            "name": "Playwright/Selenium",
            "description": "Use browser automation to render JavaScript",
            "pros": "Handles dynamic content, looks like real browser",
            "cons": "Slower, more complex setup",
            "code": "pip install playwright && playwright install"
        },
        {
            "name": "Proxy Rotation", 
            "description": "Use rotating proxies to avoid IP blocking",
            "pros": "Bypasses IP-based blocking",
            "cons": "Requires proxy service, may be costly",
            "code": "Use services like ProxyMesh, Bright Data"
        },
        {
            "name": "API Access",
            "description": "Request official API access from Easyfairs",
            "pros": "Reliable, legal, complete data",
            "cons": "Requires business relationship",
            "code": "Contact Easyfairs technical team"
        },
        {
            "name": "RSS/Sitemap",
            "description": "Use XML sitemaps or RSS feeds if available",
            "pros": "Structured data, meant for consumption",
            "cons": "May not contain all event details",
            "code": "Check /sitemap.xml, /robots.txt"
        },
        {
            "name": "Third-party Data",
            "description": "Use event listing APIs or databases",
            "pros": "Already aggregated data",
            "cons": "May not be Easyfairs-specific",
            "code": "Eventbrite API, PredictHQ, etc."
        }
    ]
    
    for i, alt in enumerate(alternatives, 1):
        print(f"\n{i}. {alt['name']}")
        print(f"   📝 {alt['description']}")
        print(f"   ✅ Pros: {alt['pros']}")
        print(f"   ⚠️  Cons: {alt['cons']}")
        print(f"   💻 Implementation: {alt['code']}")


if __name__ == "__main__":
    success = try_scrape_easyfairs_events()
    
    if not success:
        suggest_alternative_approaches()
        
        print(f"\n💡 For this POC, the 30-event catalogue we created is sufficient.")
        print("   It provides realistic test data to demonstrate the system capabilities.")