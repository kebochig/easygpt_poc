"""
Script to scrape events catalogue from Easyfairs website
"""
import sys
import os
import json
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

from app.core.config import DATA_DIR, ensure_directories
from ingestion.utils import fetch_html, clean_text
from bs4 import BeautifulSoup


def parse_date(date_str: str) -> Optional[str]:
    """
    Parse various date formats and return ISO format date.
    
    Args:
        date_str: Date string from website
        
    Returns:
        ISO format date string or None if parsing fails
    """
    if not date_str:
        return None
    
    # Clean the date string
    date_str = clean_text(date_str).strip()
    
    # Common date patterns
    patterns = [
        r'(\d{1,2})\s*-\s*(\d{1,2})\s+(\w+)\s+(\d{4})',  # 15-16 March 2025
        r'(\d{1,2})\s+(\w+)\s+(\d{4})',  # 15 March 2025
        r'(\w+)\s+(\d{1,2})\s*-\s*(\d{1,2}),?\s*(\d{4})',  # March 15-16, 2025
        r'(\w+)\s+(\d{1,2}),?\s*(\d{4})',  # March 15, 2025
    ]
    
    months = {
        'january': '01', 'jan': '01',
        'february': '02', 'feb': '02',
        'march': '03', 'mar': '03',
        'april': '04', 'apr': '04',
        'may': '05',
        'june': '06', 'jun': '06',
        'july': '07', 'jul': '07',
        'august': '08', 'aug': '08',
        'september': '09', 'sep': '09', 'sept': '09',
        'october': '10', 'oct': '10',
        'november': '11', 'nov': '11',
        'december': '12', 'dec': '12'
    }
    
    try:
        # Try pattern: 15-16 March 2025
        match = re.search(patterns[0], date_str, re.IGNORECASE)
        if match:
            day_start, day_end, month, year = match.groups()
            month_num = months.get(month.lower(), None)
            if month_num:
                return f"{year}-{month_num}-{day_start.zfill(2)}"
        
        # Try pattern: 15 March 2025
        match = re.search(patterns[1], date_str, re.IGNORECASE)
        if match:
            day, month, year = match.groups()
            month_num = months.get(month.lower(), None)
            if month_num:
                return f"{year}-{month_num}-{day.zfill(2)}"
        
        # Try pattern: March 15-16, 2025
        match = re.search(patterns[2], date_str, re.IGNORECASE)
        if match:
            month, day_start, day_end, year = match.groups()
            month_num = months.get(month.lower(), None)
            if month_num:
                return f"{year}-{month_num}-{day_start.zfill(2)}"
        
        # Try pattern: March 15, 2025
        match = re.search(patterns[3], date_str, re.IGNORECASE)
        if match:
            month, day, year = match.groups()
            month_num = months.get(month.lower(), None)
            if month_num:
                return f"{year}-{month_num}-{day.zfill(2)}"
    
    except Exception as e:
        print(f"Date parsing error for '{date_str}': {e}")
    
    return None


def extract_event_from_card(soup_card) -> Optional[Dict]:
    """
    Extract event information from an event card element.
    
    Args:
        soup_card: BeautifulSoup element representing an event card
        
    Returns:
        Event dictionary or None if extraction fails
    """
    try:
        # Extract event name
        name_elem = soup_card.find('h3') or soup_card.find('h2') or soup_card.find('a')
        event_name = clean_text(name_elem.get_text()) if name_elem else None
        
        if not event_name:
            return None
        
        # Extract event URL
        link_elem = soup_card.find('a', href=True)
        event_url = link_elem['href'] if link_elem else None
        if event_url and event_url.startswith('/'):
            event_url = 'https://www.easyfairs.com' + event_url
        
        # Extract location information
        location_text = ""
        location_elems = soup_card.find_all(text=True)
        for text in location_elems:
            text_clean = clean_text(text)
            if any(indicator in text_clean.lower() for indicator in ['venue', 'location', 'city', 'country']):
                location_text = text_clean
                break
        
        # Try to extract city and country from various elements
        city, country = extract_location(soup_card, location_text)
        
        # Extract date information
        date_text = ""
        date_elems = soup_card.find_all(['div', 'span', 'p'], class_=lambda x: x and ('date' in x.lower() or 'time' in x.lower()))
        if date_elems:
            date_text = clean_text(date_elems[0].get_text())
        else:
            # Look for date patterns in all text
            all_text = soup_card.get_text()
            date_patterns = re.findall(r'\d{1,2}\s*[-–]\s*\d{1,2}\s+\w+\s+\d{4}|\d{1,2}\s+\w+\s+\d{4}', all_text)
            if date_patterns:
                date_text = date_patterns[0]
        
        start_date = parse_date(date_text)
        
        # Extract description if available
        description_elem = soup_card.find('p') or soup_card.find('div', class_=lambda x: x and 'description' in x.lower())
        description = clean_text(description_elem.get_text()) if description_elem else f"{event_name} is an Easyfairs event."
        
        # Generate event ID
        event_id = generate_event_id(event_name, city, country)
        
        # Determine sector from event name
        sector = determine_sector(event_name, description)
        
        # Default venue if not found
        venue = extract_venue(soup_card) or f"Event Venue {city}" if city else "Event Venue"
        
        # Create end date (assume 2-day event if not specified)
        end_date = start_date  # For now, same as start date
        
        event = {
            "event_id": event_id,
            "name": event_name,
            "country": country or "Unknown",
            "city": city or "Unknown", 
            "venue": venue,
            "start_date": start_date or "2025-12-01",  # Default date
            "end_date": end_date or "2025-12-01",
            "sector": sector,
            "website_url": event_url or f"https://www.easyfairs.com/events/{event_id}",
            "description": description[:200] + "..." if len(description) > 200 else description
        }
        
        return event
        
    except Exception as e:
        print(f"Error extracting event from card: {e}")
        return None


def extract_location(soup_card, location_text: str) -> tuple:
    """Extract city and country from card."""
    city = None
    country = None
    
    # Look for common country patterns
    countries = [
        'Belgium', 'Netherlands', 'Germany', 'France', 'Switzerland', 
        'United Kingdom', 'Spain', 'Italy', 'Austria', 'Sweden',
        'Norway', 'Denmark', 'Finland', 'Poland', 'Czech Republic'
    ]
    
    # Check location text
    if location_text:
        for c in countries:
            if c.lower() in location_text.lower():
                country = c
                break
    
    # Check all text in card
    if not country:
        all_text = soup_card.get_text()
        for c in countries:
            if c.lower() in all_text.lower():
                country = c
                break
    
    # Extract city (often appears before country)
    if country and location_text:
        parts = location_text.split(',')
        for part in parts:
            part = clean_text(part).strip()
            if part and part != country and len(part) > 2:
                city = part
                break
    
    return city, country


def extract_venue(soup_card) -> Optional[str]:
    """Extract venue information from card."""
    venue_indicators = ['venue', 'hall', 'center', 'centre', 'expo', 'messe']
    
    all_text = soup_card.get_text()
    lines = all_text.split('\n')
    
    for line in lines:
        line_clean = clean_text(line).strip()
        if any(indicator in line_clean.lower() for indicator in venue_indicators):
            return line_clean
    
    return None


def generate_event_id(name: str, city: str, country: str) -> str:
    """Generate a unique event ID."""
    # Clean and shorten name
    name_clean = re.sub(r'[^a-zA-Z0-9\s]', '', name)
    name_parts = name_clean.lower().split()[:2]  # Take first 2 words
    name_short = '_'.join(name_parts)
    
    # Country code
    country_codes = {
        'belgium': 'be', 'netherlands': 'nl', 'germany': 'de',
        'france': 'fr', 'switzerland': 'ch', 'united kingdom': 'uk',
        'spain': 'es', 'italy': 'it', 'austria': 'at'
    }
    
    country_code = country_codes.get(country.lower() if country else '', 'eu')
    
    # Add year
    current_year = datetime.now().year
    year = str(current_year + 1)[-2:]  # Next year, last 2 digits
    
    return f"evt_{country_code}_{name_short}_{year}"


def determine_sector(name: str, description: str) -> str:
    """Determine event sector from name and description."""
    text = (name + " " + description).lower()
    
    sector_keywords = {
        'Packaging': ['packaging', 'empack', 'pack'],
        'Logistics & Supply Chain': ['logistics', 'logistica', 'supply', 'warehouse', 'transport'],
        'Security & Safety': ['security', 'safety', 'surveillance'],
        'Cleaning & Hygiene': ['cleaning', 'hygiene', 'cleaner'],
        'Food Technology': ['food', 'foodtech', 'beverage'],
        'Industrial Automation': ['automation', 'robot', 'industry 4.0'],
        'Healthcare Technology': ['health', 'medical', 'healthcare'],
        'Energy & Environment': ['energy', 'environment', 'renewable', 'solar'],
        'Maritime & Offshore': ['maritime', 'offshore', 'shipping'],
        'Construction & Building': ['construction', 'building', 'bau']
    }
    
    for sector, keywords in sector_keywords.items():
        if any(keyword in text for keyword in keywords):
            return sector
    
    return 'Trade Show'


def scrape_events_page(url: str, max_events: int = 30) -> List[Dict]:
    """
    Scrape events from the Easyfairs events page.
    
    Args:
        url: URL of the events page
        max_events: Maximum number of events to scrape
        
    Returns:
        List of event dictionaries
    """
    print(f"Scraping events from: {url}")
    
    try:
        html = fetch_html(url)
        if not html:
            print("Failed to fetch HTML content")
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # Look for event cards/items
        event_selectors = [
            '.event-card',
            '.event-item', 
            '.event-listing',
            'article',
            '.card',
            '[class*="event"]',
            '.col-md-4',  # Common Bootstrap grid item
            '.col-sm-6',
        ]
        
        events = []
        
        for selector in event_selectors:
            event_cards = soup.select(selector)
            if event_cards:
                print(f"Found {len(event_cards)} potential event cards using selector: {selector}")
                
                for card in event_cards[:max_events]:
                    event = extract_event_from_card(card)
                    if event and event not in events:
                        events.append(event)
                        print(f"  Extracted: {event['name']} - {event['city']}, {event['country']}")
                        
                        if len(events) >= max_events:
                            break
                
                if events:
                    break
        
        # If no events found with selectors, try a more generic approach
        if not events:
            print("No events found with standard selectors, trying generic approach...")
            
            # Look for links containing event-like patterns
            links = soup.find_all('a', href=True)
            potential_events = []
            
            for link in links:
                href = link.get('href', '')
                text = clean_text(link.get_text())
                
                # Event URL patterns
                if '/events/' in href or text and len(text) > 10:
                    parent = link.find_parent(['div', 'article', 'section'])
                    if parent:
                        event = extract_event_from_card(parent)
                        if event and event not in potential_events:
                            potential_events.append(event)
                            if len(potential_events) >= max_events:
                                break
            
            events = potential_events
        
        print(f"Successfully scraped {len(events)} events")
        return events
        
    except Exception as e:
        print(f"Error scraping events page: {e}")
        return []


def create_events_catalogue(max_events: int = 30):
    """
    Create events catalogue by scraping the Easyfairs website.
    """
    print("Creating events catalogue from Easyfairs website...")
    
    ensure_directories()
    
    # Try multiple pages to get more events
    base_url = "https://www.easyfairs.com/events/"
    urls_to_try = [
        f"{base_url}?page=1",
        f"{base_url}?page=2",
        f"{base_url}",
    ]
    
    all_events = []
    
    for url in urls_to_try:
        try:
            page_events = scrape_events_page(url, max_events - len(all_events))
            
            # Add unique events
            for event in page_events:
                if not any(e['event_id'] == event['event_id'] for e in all_events):
                    all_events.append(event)
            
            print(f"Total events collected: {len(all_events)}")
            
            if len(all_events) >= max_events:
                break
                
        except Exception as e:
            print(f"Error processing {url}: {e}")
            continue
    
    # If we still don't have enough events, add some fallback events
    if len(all_events) < 10:
        print("Adding fallback sample events...")
        fallback_events = generate_fallback_events()
        all_events.extend(fallback_events)
    
    # Save to JSON file
    output_file = DATA_DIR / "events_catalogue.json"
    
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(all_events[:max_events], f, indent=2, ensure_ascii=False)
        
        print(f"Events catalogue saved to {output_file}")
        print(f"Total events in catalogue: {len(all_events[:max_events])}")
        
        # Print summary
        countries = {}
        sectors = {}
        for event in all_events[:max_events]:
            country = event.get('country', 'Unknown')
            sector = event.get('sector', 'Unknown')
            countries[country] = countries.get(country, 0) + 1
            sectors[sector] = sectors.get(sector, 0) + 1
        
        print("\nCountry distribution:")
        for country, count in sorted(countries.items()):
            print(f"  {country}: {count}")
        
        print("\nSector distribution:")
        for sector, count in sorted(sectors.items()):
            print(f"  {sector}: {count}")
        
        return all_events[:max_events]
        
    except Exception as e:
        print(f"Error saving events catalogue: {e}")
        return []


def generate_fallback_events() -> List[Dict]:
    """Generate fallback events if scraping fails."""
    return [
        {
            "event_id": "evt_be_packaging_25",
            "name": "Empack Brussels 2025",
            "country": "Belgium",
            "city": "Brussels",
            "venue": "Brussels Expo",
            "start_date": "2025-12-15",
            "end_date": "2025-12-16", 
            "sector": "Packaging",
            "website_url": "https://www.easyfairs.com/empack-brussels/2025",
            "description": "Belgium's leading packaging exhibition connecting packaging professionals and suppliers."
        },
        # Add more fallback events as needed
    ]


if __name__ == "__main__":
    events = create_events_catalogue(max_events=30)
    
    if events:
        print(f"\n✅ Successfully created events catalogue with {len(events)} events")
        
        # Show first few events
        print("\nSample events:")
        for i, event in enumerate(events[:5]):
            print(f"{i+1}. {event['name']} - {event['city']}, {event['country']} ({event['start_date']})")
        
        if len(events) > 5:
            print(f"... and {len(events) - 5} more events")
    else:
        print("❌ Failed to create events catalogue")