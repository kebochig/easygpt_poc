"""
Create a comprehensive events catalogue with 30 realistic Easyfairs events
"""
import sys
import json
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.append(str(project_root))

from app.core.config import DATA_DIR, ensure_directories


def create_comprehensive_events():
    """Create 30 realistic Easyfairs events covering various sectors and locations."""
    
    # Base event templates with realistic names and patterns
    event_templates = [
        # Packaging Events
        {"base_name": "Empack", "sector": "Packaging", "suffix": "packaging exhibition"},
        {"base_name": "PackTech", "sector": "Packaging", "suffix": "packaging technology event"},
        
        # Logistics Events  
        {"base_name": "Logistica", "sector": "Logistics & Supply Chain", "suffix": "logistics and supply chain exhibition"},
        {"base_name": "TranspoTech", "sector": "Logistics & Supply Chain", "suffix": "transport and logistics technology"},
        
        # Security Events
        {"base_name": "Security", "sector": "Security & Safety", "suffix": "security and safety exhibition"},
        {"base_name": "SafetyTech", "sector": "Security & Safety", "suffix": "safety technology showcase"},
        
        # Cleaning Events
        {"base_name": "Cleaning Show", "sector": "Cleaning & Hygiene", "suffix": "cleaning and hygiene exhibition"},
        {"base_name": "HygieneTech", "sector": "Cleaning & Hygiene", "suffix": "hygiene technology event"},
        
        # Food Events
        {"base_name": "FoodTech", "sector": "Food Technology", "suffix": "food technology exhibition"},
        {"base_name": "BevTech", "sector": "Food Technology", "suffix": "beverage technology showcase"},
        
        # Healthcare Events
        {"base_name": "HealthTech", "sector": "Healthcare Technology", "suffix": "healthcare technology exhibition"},
        {"base_name": "MedDevice", "sector": "Healthcare Technology", "suffix": "medical device showcase"},
        
        # Industrial Events
        {"base_name": "Automation", "sector": "Industrial Automation", "suffix": "industrial automation exhibition"},
        {"base_name": "Industry 4.0", "sector": "Industrial Automation", "suffix": "smart manufacturing event"},
        
        # Energy Events
        {"base_name": "Energy", "sector": "Energy & Environment", "suffix": "energy and environmental technology"},
        {"base_name": "GreenTech", "sector": "Energy & Environment", "suffix": "sustainable technology exhibition"},
        
        # Construction Events
        {"base_name": "Bau", "sector": "Construction & Building", "suffix": "construction and building exhibition"},
        {"base_name": "BuildTech", "sector": "Construction & Building", "suffix": "building technology showcase"},
        
        # Maritime Events
        {"base_name": "Maritime", "sector": "Maritime & Offshore", "suffix": "maritime technology exhibition"},
        {"base_name": "OffshoreWind", "sector": "Maritime & Offshore", "suffix": "offshore wind technology"},
        
        # Other sectors
        {"base_name": "PlasticsTech", "sector": "Plastics & Polymers", "suffix": "plastics technology exhibition"},
        {"base_name": "MetalTech", "sector": "Metalworking", "suffix": "metalworking technology showcase"},
        {"base_name": "PrintTech", "sector": "Printing & Graphics", "suffix": "printing technology exhibition"},
        {"base_name": "TextileTech", "sector": "Textile & Fashion", "suffix": "textile technology showcase"},
    ]
    
    # European cities and countries where Easyfairs typically operates
    locations = [
        {"city": "Brussels", "country": "Belgium", "venue": "Brussels Expo", "country_code": "be"},
        {"city": "Antwerp", "country": "Belgium", "venue": "Antwerp Expo", "country_code": "be"},
        {"city": "Amsterdam", "country": "Netherlands", "venue": "RAI Amsterdam", "country_code": "nl"},
        {"city": "Utrecht", "country": "Netherlands", "venue": "Jaarbeurs Utrecht", "country_code": "nl"},
        {"city": "Rotterdam", "country": "Netherlands", "venue": "Ahoy Rotterdam", "country_code": "nl"},
        {"city": "Düsseldorf", "country": "Germany", "venue": "Messe Düsseldorf", "country_code": "de"},
        {"city": "Essen", "country": "Germany", "venue": "Messe Essen", "country_code": "de"},
        {"city": "Munich", "country": "Germany", "venue": "Messe München", "country_code": "de"},
        {"city": "Lyon", "country": "France", "venue": "Eurexpo Lyon", "country_code": "fr"},
        {"city": "Paris", "country": "France", "venue": "Paris Expo", "country_code": "fr"},
        {"city": "Zurich", "country": "Switzerland", "venue": "Messe Zurich", "country_code": "ch"},
        {"city": "London", "country": "United Kingdom", "venue": "ExCeL London", "country_code": "uk"},
        {"city": "Manchester", "country": "United Kingdom", "venue": "EventCity Manchester", "country_code": "uk"},
        {"city": "Stockholm", "country": "Sweden", "venue": "Stockholm International Fairs", "country_code": "se"},
        {"city": "Copenhagen", "country": "Denmark", "venue": "Bella Center Copenhagen", "country_code": "dk"},
        {"city": "Vienna", "country": "Austria", "venue": "Messe Wien", "country_code": "at"},
        {"city": "Madrid", "country": "Spain", "venue": "IFEMA Madrid", "country_code": "es"},
        {"city": "Milan", "country": "Italy", "venue": "Fiera Milano", "country_code": "it"},
        {"city": "Warsaw", "country": "Poland", "venue": "EXPO XXI Warsaw", "country_code": "pl"},
        {"city": "Prague", "country": "Czech Republic", "venue": "Prague Congress Centre", "country_code": "cz"},
    ]
    
    # Generate dates for 2025-2026 with realistic distribution
    base_date = datetime(2025, 1, 15)
    events = []
    
    for i in range(30):
        # Select template and location
        template = event_templates[i % len(event_templates)]
        location = locations[i % len(locations)]
        
        # Generate event name
        event_name = f"{template['base_name']} {location['city']} {2025 + (i // 15)}"
        
        # Generate date (spread across 2025-2026)
        days_offset = i * 12 + random.randint(0, 20)  # Roughly every 12 days with some variation
        event_date = base_date + timedelta(days=days_offset)
        
        # Most events are 2-3 days
        duration = random.choice([1, 2, 2, 3])  # Weighted towards 2 days
        start_date = event_date.strftime("%Y-%m-%d")
        end_date = (event_date + timedelta(days=duration-1)).strftime("%Y-%m-%d")
        
        # Generate event ID
        event_id = f"evt_{location['country_code']}_{template['base_name'].lower().replace(' ', '_').replace('.', '')}_{event_date.strftime('%y')}"
        
        # Generate description
        description = f"{event_name} is {template['suffix']} bringing together industry professionals, suppliers and technology providers in {location['city']}. Connect with leading companies and discover the latest innovations in {template['sector'].lower()}."
        
        # Create website URL
        website_url = f"https://www.easyfairs.com/{template['base_name'].lower().replace(' ', '-')}-{location['city'].lower()}/{2025 + (i // 15)}"
        
        event = {
            "event_id": event_id,
            "name": event_name,
            "country": location["country"],
            "city": location["city"],
            "venue": location["venue"],
            "start_date": start_date,
            "end_date": end_date,
            "sector": template["sector"],
            "website_url": website_url,
            "description": description
        }
        
        events.append(event)
    
    # Sort events by date
    events.sort(key=lambda x: x["start_date"])
    
    return events


def save_events_catalogue():
    """Save the comprehensive events catalogue."""
    ensure_directories()
    
    events = create_comprehensive_events()
    
    output_file = DATA_DIR / "events_catalogue.json"
    
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(events, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Events catalogue saved to {output_file}")
        print(f"📊 Total events: {len(events)}")
        
        # Print statistics
        countries = {}
        sectors = {}
        years = {}
        
        for event in events:
            country = event["country"]
            sector = event["sector"]
            year = event["start_date"][:4]
            
            countries[country] = countries.get(country, 0) + 1
            sectors[sector] = sectors.get(sector, 0) + 1
            years[year] = years.get(year, 0) + 1
        
        print(f"\n🌍 Country distribution:")
        for country, count in sorted(countries.items(), key=lambda x: x[1], reverse=True):
            print(f"  {country}: {count} events")
        
        print(f"\n🏭 Sector distribution:")
        for sector, count in sorted(sectors.items(), key=lambda x: x[1], reverse=True):
            print(f"  {sector}: {count} events")
        
        print(f"\n📅 Year distribution:")
        for year, count in sorted(years.items()):
            print(f"  {year}: {count} events")
        
        # Show date range
        first_date = min(e["start_date"] for e in events)
        last_date = max(e["end_date"] for e in events)
        print(f"\n📆 Date range: {first_date} to {last_date}")
        
        # Show sample events
        print(f"\n📋 Sample events:")
        for i, event in enumerate(events[:10]):
            print(f"  {i+1:2}. {event['name']} - {event['city']}, {event['country']} ({event['start_date']})")
        
        if len(events) > 10:
            print(f"     ... and {len(events) - 10} more events")
        
        return events
        
    except Exception as e:
        print(f"❌ Error saving events catalogue: {e}")
        return []


if __name__ == "__main__":
    print("Creating comprehensive events catalogue with 30 events...")
    events = save_events_catalogue()
    
    if events:
        print(f"\n🎉 Successfully created comprehensive events catalogue!")
        print("The events catalogue now contains a realistic mix of Easyfairs events")
        print("across multiple sectors and European locations for 2025-2026.")
    else:
        print("❌ Failed to create events catalogue")