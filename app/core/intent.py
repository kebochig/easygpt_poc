"""
Intent detection module for EasyGPT POC
Supports LLM-based intent detection with rule-based fallback.
"""
import re
import json
import calendar
from datetime import date
from typing import Literal, Tuple, Dict, Any, Optional

from app.core.retrieval import EVENTS_CATALOGUE, find_event_by_name
from app.core.llm_multi_provider import call_llm

# Define intent types
Intent = Literal[
    "general_easyfairs",
    "exhibitor_general", 
    "events_near_me",
    "event_specific",
    "greeting",
    "out_of_scope"
]


def detect_intent_rule_based(user_query: str) -> Tuple[Intent, Dict[str, Any]]:
    """Detect user intent from query using rule-based classification.
    
    Args:
        user_query: The user's input query
        
    Returns:
        Tuple of (intent_type, metadata_dict)
    """
    # Clean and normalize query
    text = user_query.lower().strip()
    
    # 1. Greeting/conversational intent detection
    greeting_keywords = ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening"]
    gratitude_keywords = ["thanks", "thank you", "appreciate", "grateful", "helpful", "perfect", "great", "excellent"]
    farewell_keywords = ["bye", "goodbye", "see you", "talk later", "that's all", "thats all"]
    
    if len(text.split()) <= 8:
        if any(keyword in text for keyword in greeting_keywords):
            return "greeting", {"greeting_type": "hello"}
        if any(keyword in text for keyword in gratitude_keywords):
            return "greeting", {"greeting_type": "thanks"}
        if any(keyword in text for keyword in farewell_keywords):
            return "greeting", {"greeting_type": "goodbye"}
    
    # 2. Exhibitor intent detection
    exhibitor_keywords = [
        "exhibit", "exhibitor", "exhibiting", "stand", "booth", 
        "sponsor", "sponsorship", "display", "showcase", "participate"
    ]
    
    if any(keyword in text for keyword in exhibitor_keywords):
        return "exhibitor_general", {}
    
    # 3. Events near me detection
    near_me_patterns = [
        # Generic "near me" / location queries
        r"events?\s+near\s+me",
        r"events?\s+in\s+([a-z\s]+)",
        r"upcoming\s+events?",
        r"events?\s+around\s+([a-z\s]+)",
        r"local\s+events?",
        r"events?\s+nearby",
        # Common phrasings like "events happening in London"
        r"events?\s+happening\s+in\s+([a-z\s]+)",
        r"whats?\s+on\s+in\s+([a-z\s]+)",
        r"whats?\s+happening\s+in\s+([a-z\s]+)"
    ]
    
    for pattern in near_me_patterns:
        match = re.search(pattern, text)
        if match:
            # Try to extract location from pattern
            country, city = extract_location_from_query(text)
            # Try to extract an explicit date range (e.g. "Jan 2026")
            start_date, end_date = extract_month_year_range(text)
            metadata: Dict[str, Any] = {"country": country, "city": city}
            if start_date and end_date:
                metadata["start_date"] = start_date
                metadata["end_date"] = end_date
            return "events_near_me", metadata
    
    # 4. Event-specific detection
    # Check if query mentions a known event name
    for event in EVENTS_CATALOGUE:
        event_name_parts = event["name"].lower().split()
        
        # Check if significant parts of event name appear in query
        matches = sum(1 for part in event_name_parts if part in text and len(part) > 3)
        
        # If 2+ significant words match, consider it event-specific
        if matches >= 2 or event["name"].lower() in text:
            return "event_specific", {"event_id": event["event_id"], "event_name": event["name"]}
    
    # Alternative event-specific detection: check for event-related keywords + city/sector
    event_indicators = ["event", "exhibition", "expo", "fair", "show", "conference"]
    if any(indicator in text for indicator in event_indicators):
        # Look for city or sector mentions
        for event in EVENTS_CATALOGUE:
            if (event["city"].lower() in text or 
                event["sector"].lower() in text or
                any(word in text for word in event["sector"].lower().split())):
                return "event_specific", {"event_id": event["event_id"], "event_name": event["name"]}
    
    # 5. Out of scope detection
    out_of_scope_indicators = [
        "weather", "news", "sports", "politics", "personal",
        "recipe", "travel booking", "restaurant", "movie", 
        "music", "shopping", "price check", "stock market"
    ]
    
    if any(indicator in text for indicator in out_of_scope_indicators):
        return "out_of_scope", {}
    
    # 6. Default to general Easyfairs
    return "general_easyfairs", {}


LLM_INTENT_SYSTEM_PROMPT = """
You are an intent classification assistant for the Easyfairs EasyGPT public assistant.

Your job is to look at a single user query and decide which one of the following
intents it belongs to, and extract any relevant metadata.

Possible intents:
- general_easyfairs: questions about Easyfairs as a company, who they are,
  how they work, sustainability, careers, value proposition, how Easyfairs helps businesses.
  Use this for:
  * "How can Easyfairs help my [industry] company?"
  * "What value does Easyfairs provide to [industry]?"
  * "How do you help [industry] businesses?"
  * General questions about Easyfairs' approach, benefits, or services
  IMPORTANT: If user asks "how/why" Easyfairs can help WITHOUT explicitly asking for events, use general_easyfairs.
  
- exhibitor_general: questions about exhibiting, stands/booths, packages,
  sponsorship, lead generation, ROI, benefits of exhibiting.
  
- greeting: conversational inputs like "hello", "hi", "thanks", "thank you", "goodbye".
  Short social interactions, acknowledgments, gratitude expressions, or phatic statements.
  Includes: greetings, thanks/appreciation, farewells.
  
- events_near_me: requests to FIND or LIST events by:
  * Location (e.g. "events in Belgium", "events near me")
  * Time period (e.g. "events in Jan 2026", "upcoming events")
  * Industry sector (e.g. "logistics events", "healthcare events", "which events are packaging related")
  * Any combination of the above
  Use this when user explicitly asks for:
  * "What events...?"
  * "List events..."
  * "Show me events..."
  * "Events coming up..."
  * "Do you have events for..."
  This intent covers ANY request to discover or list multiple events.
  IMPORTANT: Only use if user is explicitly asking to SEE/FIND/LIST events, not just asking HOW Easyfairs helps.
  
- event_specific: questions about ONE particular named event
  (e.g. "Empack Brussels 2025", "tell me about MedDevice London 2025").
  Must include a specific event name or identifier.
  
- out_of_scope: everything else completely outside Easyfairs / events / exhibiting
  (e.g. weather, news, recipes, unrelated topics).

IMPORTANT: 
- "How can Easyfairs help my [industry] company?" → general_easyfairs (value proposition)
- "What events do you have for [industry]?" → events_near_me (list events)
- ALWAYS extract sector/industry keywords to the "sector" field regardless of intent.
- Extract time periods to the "period_text" field.
- The key distinction: If asking HOW/WHY Easyfairs helps → general_easyfairs. If asking WHAT/WHICH events → events_near_me.

Return a JSON object ONLY, with keys:
- intent: one of ["general_easyfairs", "exhibitor_general",
  "events_near_me", "event_specific", "greeting", "out_of_scope"].
- country: nullable string (e.g. "Belgium").
- city: nullable string (e.g. "Brussels").
- sector: nullable string for industry/sector mentions (e.g. "logistics", "packaging", "healthcare", "tech", "technology").
  Extract ANY industry/sector keyword from the query.
- event_name: nullable string if the user clearly refers to a
  specific event name.
- period_text: nullable string describing any time period mentioned
  (e.g. "Jan 2026", "between March and May 2026", "next 5 months", "this year").
  Include ANY time reference the user mentions, whether absolute or relative.

Examples:
- "logistics events in Jan 2026" → intent="events_near_me", sector="logistics", period_text="Jan 2026"
- "packaging shows" → intent="events_near_me", sector="packaging"
- "what events about packaging are coming up" → intent="events_near_me", sector="packaging"
- "do you have events for healthcare in Belgium" → intent="events_near_me", sector="healthcare", country="Belgium"
- "list all tech events" → intent="events_near_me", sector="tech"
- "how can easyfairs help my packaging company" → intent="general_easyfairs", sector="packaging"
- "what value does easyfairs provide to logistics companies" → intent="general_easyfairs", sector="logistics"
- "why should a tech company work with easyfairs" → intent="general_easyfairs", sector="tech"
- "tell me about MedDevice London 2025" → intent="event_specific", event_name="MedDevice London 2025"
- "what does easyfairs do" → intent="general_easyfairs"
- "benefits of exhibiting" → intent="exhibitor_general"

Do NOT include explanations, only valid JSON.
"""


def detect_intent_llm(user_query: str, conversation_context: str = None) -> Tuple[Intent, Dict[str, Any]]:
    """LLM-based intent detector with rule-based fallback.

    Uses the multi-provider LLM to classify the intent and extract
    lightweight metadata. If the LLM call fails or returns
    unexpected output, falls back to the rule-based detector.
    
    Args:
        user_query: Current user query
        conversation_context: Optional recent conversation history for context-aware detection
    """
    try:
        # If conversation context provided, include it in the prompt
        if conversation_context:
            enhanced_query = f"""Recent conversation:
{conversation_context}

Current user query: {user_query}

Note: If the user's query is a simple affirmative ("yes", "sure", "tell me more") or vague follow-up, use the conversation context to infer their intent. For example, if the assistant just suggested showing events, and the user says "yes", classify as events_near_me."""
            response = call_llm(LLM_INTENT_SYSTEM_PROMPT, enhanced_query)
        else:
            response = call_llm(LLM_INTENT_SYSTEM_PROMPT, user_query)
        print(f"🤖 LLM INTENT RAW RESPONSE: {response[:200]}..." if len(response) > 200 else f"🤖 LLM INTENT RAW RESPONSE: {response}")
        
        # Try to extract JSON from response (handles cases where LLM adds text around JSON)
        response = response.strip()
        
        # Look for JSON block in markdown code fences
        if "```json" in response:
            start = response.find("```json") + 7
            end = response.find("```", start)
            response = response[start:end].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            response = response[start:end].strip()
        
        # Try to find JSON object if LLM added extra text
        if not response.startswith("{"):
            json_start = response.find("{")
            if json_start != -1:
                response = response[json_start:]
        
        data = json.loads(response)

        intent_str = data.get("intent", "general_easyfairs")
        if intent_str not in [
            "general_easyfairs",
            "exhibitor_general",
            "events_near_me",
            "event_specific",
            "greeting",
            "out_of_scope",
        ]:
            raise ValueError(f"Unknown intent from LLM: {intent_str}")

        metadata: Dict[str, Any] = {}
        for key in ["country", "city", "event_name", "period_text", "sector"]:
            value = data.get(key)
            if value:
                metadata[key] = value
        
        # If period_text is provided, try to parse it into start_date/end_date
        period_text = metadata.get("period_text")
        if period_text and "start_date" not in metadata:
            # Use LLM to convert any time period (absolute or relative) to actual dates
            start_date, end_date = convert_period_to_dates(period_text)
            if start_date and end_date:
                metadata["start_date"] = start_date
                metadata["end_date"] = end_date
                print(f"✅ Parsed period_text '{period_text}' -> {start_date} to {end_date}")

        # If the LLM says events_near_me but we have no location or period,
        # we still pass events_near_me and let downstream apply defaults.
        return intent_str, metadata

    except Exception as e:
        print(f"LLM intent detection failed, falling back to rule-based: {e}")
        return detect_intent_rule_based(user_query)


def detect_intent(user_query: str, conversation_manager=None) -> Tuple[Intent, Dict[str, Any]]:
    """Public entry point for intent detection.

    Tries LLM-based intent first, then falls back to rule-based
    detection if anything goes wrong.
    
    Args:
        user_query: User's question
        conversation_manager: Optional conversation manager to check for listed events context
    """
    # Check if this is a follow-up query about recently listed events
    if conversation_manager and conversation_manager.has_listed_events():
        query_lower = user_query.lower()
        
        # Patterns that indicate user wants more info about listed events
        follow_up_patterns = [
            r"tell me (more )?about",
            r"more (info|information|details)",
            r"what about",
            r"(can|could) you (tell|give).*more",
            r"interested in",
            r"want to know (more )?about",
            r"details (on|about|for)",
            r"information (on|about|for)",
            r"(the )?(first|second|third|last|all)( one| event)?",
        ]
        
        is_follow_up = any(re.search(pattern, query_lower) for pattern in follow_up_patterns)
        
        if is_follow_up:
            # Try to identify which event(s) the user is asking about
            listed_events = conversation_manager.get_listed_events()
            
            # Check for "all" or "all of them"
            if re.search(r"\b(all|each|every)( of (them|these|those|the events))?\b", query_lower):
                print(f"🔍 FOLLOW-UP DETECTED: User asking about ALL {len(listed_events)} listed events")
                return "events_follow_up_all", {"events": listed_events}
            
            # Check for ordinal references (first, second, etc.)
            ordinal_match = re.search(r"(first|second|third|fourth|fifth|last)", query_lower)
            if ordinal_match:
                ordinal = ordinal_match.group(1)
                ordinal_map = {"first": 0, "second": 1, "third": 2, "fourth": 3, "fifth": 4, "last": -1}
                idx = ordinal_map.get(ordinal, 0)
                
                if idx == -1 or idx < len(listed_events):
                    event = listed_events[idx]
                    print(f"🔍 FOLLOW-UP DETECTED: User asking about {ordinal} event: {event['name']}")
                    return "event_specific", {"event_id": event["event_id"], "event_name": event["name"]}
            
            # Check if query mentions any event name from the list
            for event in listed_events:
                event_name_lower = event["name"].lower()
                # Check for significant words from event name (at least 3 chars)
                event_words = [word for word in event_name_lower.split() if len(word) >= 3]
                
                # If 2+ significant words match, it's likely this event
                matches = sum(1 for word in event_words if word in query_lower)
                if matches >= 2:
                    print(f"🔍 FOLLOW-UP DETECTED: User asking about specific event: {event['name']}")
                    return "event_specific", {"event_id": event["event_id"], "event_name": event["name"]}
                
                # Also check for city or sector mentions
                if event["city"].lower() in query_lower or event["sector"].lower() in query_lower:
                    matching_count = sum(
                        1 for e in listed_events 
                        if e["city"].lower() in query_lower or e["sector"].lower() in query_lower
                    )
                    # Only match if it's unique to this event in the list
                    if matching_count == 1:
                        print(f"🔍 FOLLOW-UP DETECTED: User asking about event by location/sector: {event['name']}")
                        return "event_specific", {"event_id": event["event_id"], "event_name": event["name"]}
            
            # Generic follow-up without specific event identified - provide overview
            print(f"🔍 FOLLOW-UP DETECTED: Generic follow-up about listed events")
            return "events_follow_up_all", {"events": listed_events}
    
    # Get conversation context for better intent detection
    conv_context = None
    if conversation_manager and len(conversation_manager.messages) >= 2:
        # Build context from last 3 exchanges (6 messages)
        recent_msgs = conversation_manager.messages[-6:]
        context_lines = []
        for msg in recent_msgs:
            role = "User" if msg.role == "user" else "Assistant"
            context_lines.append(f"{role}: {msg.content}")
        
        if context_lines:
            conv_context = "\n".join(context_lines)
            print(f"💬 CONVERSATION CONTEXT for intent detection ({len(conv_context)} chars)")
    
    return detect_intent_llm(user_query, conv_context)


def convert_period_to_dates(period_text: str) -> Tuple[Optional[str], Optional[str]]:
    """Convert any time period (absolute or relative) to actual ISO date strings using LLM.
    
    Args:
        period_text: Time period description (e.g., "Jan 2026", "next 5 months", "this year")
        
    Returns:
        Tuple of (start_date, end_date) as ISO date strings (YYYY-MM-DD)
    """
    from datetime import datetime
    
    today = datetime.utcnow().date()
    current_date_str = today.isoformat()
    
    conversion_prompt = f"""
Today's date is: {current_date_str}

Convert this time period to specific start and end dates: "{period_text}"

Rules:
- For "Jan 2026" or "January 2026" -> start: 2026-01-01, end: 2026-01-31
- For "next X months" -> start: today, end: today + X months
- For "next year" -> start: today, end: one year from today
- For "this year" -> start: today, end: end of current year
- For "Q1 2026" -> start: 2026-01-01, end: 2026-03-31
- For ranges like "March to May 2026" -> start: 2026-03-01, end: 2026-05-31

Return ONLY a JSON object with:
{{
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD"
}}

Do not include explanations.
"""
    
    try:
        response = call_llm("You are a date conversion assistant. Convert time periods to ISO dates.", conversion_prompt)
        
        # Extract JSON
        response = response.strip()
        if "```json" in response:
            start = response.find("```json") + 7
            end = response.find("```", start)
            response = response[start:end].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            response = response[start:end].strip()
        
        if not response.startswith("{"):
            json_start = response.find("{")
            if json_start != -1:
                response = response[json_start:]
        
        data = json.loads(response)
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        
        if start_date and end_date:
            print(f"📅 LLM converted '{period_text}' -> {start_date} to {end_date}")
            return start_date, end_date
        
    except Exception as e:
        print(f"⚠️ LLM date conversion failed for '{period_text}': {e}")
        # Fall back to regex-based extraction
        return extract_month_year_range(period_text)
    
    return None, None


def extract_month_year_range(query: str) -> Tuple[Optional[str], Optional[str]]:
    """Extract a month/year range from the query using regex (fallback method).

    Supports:
    - Single month/year: "Jan 2026", "January 2026"
    - Multi-month ranges in a single year:
      - "between March and May 2026"
      - "from March to May 2026"
      - "March to May 2026"
    Returns ISO date strings (YYYY-MM-DD) for start and end.
    """
    months = {
        "january": 1, "jan": 1,
        "february": 2, "feb": 2,
        "march": 3, "mar": 3,
        "april": 4, "apr": 4,
        "may": 5,
        "june": 6, "jun": 6,
        "july": 7, "jul": 7,
        "august": 8, "aug": 8,
        "september": 9, "sep": 9, "sept": 9,
        "october": 10, "oct": 10,
        "november": 11, "nov": 11,
        "december": 12, "dec": 12,
    }

    query_lower = query.lower()

    # 1) Multi-month range in the same year
    # e.g. "between march and may 2026", "march to may 2026"
    range_match = re.search(r"\b([a-z]{3,9})\s+(?:to|and)\s+([a-z]{3,9})\s+(20\d{2})\b", query_lower)
    if range_match:
        month_name_start, month_name_end, year_str = range_match.groups()
        m_start = months.get(month_name_start)
        m_end = months.get(month_name_end)
        if m_start and m_end:
            year = int(year_str)
            # Ensure ordering
            if m_start > m_end:
                m_start, m_end = m_end, m_start
            start = date(year, m_start, 1)
            last_day = calendar.monthrange(year, m_end)[1]
            end = date(year, m_end, last_day)
            return start.isoformat(), end.isoformat()

    # 2) Single month/year: "jan 2026" or "january 2026"
    match = re.search(r"\b([a-z]{3,9})\s+(20\d{2})\b", query_lower)
    if not match:
        return None, None

    month_name, year_str = match.groups()
    month_num = months.get(month_name)
    if not month_num:
        return None, None

    year = int(year_str)
    # Get last day of month
    last_day = calendar.monthrange(year, month_num)[1]
    start = date(year, month_num, 1)
    end = date(year, month_num, last_day)
    return start.isoformat(), end.isoformat()


def extract_location_from_query(query: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Extract country and city information from query text.
    
    Args:
        query: User query text
        
    Returns:
        Tuple of (country, city) or (None, None) if not found
    """
    # Get all countries and cities from events catalogue
    all_countries = set(event["country"] for event in EVENTS_CATALOGUE)
    all_cities = set(event["city"] for event in EVENTS_CATALOGUE)
    
    query_lower = query.lower()
    
    # Find country matches
    found_country = None
    for country in all_countries:
        if country.lower() in query_lower:
            found_country = country
            break
    
    # Find city matches
    found_city = None
    for city in all_cities:
        if city.lower() in query_lower:
            found_city = city
            break
    
    return found_country, found_city


def get_intent_confidence(user_query: str, detected_intent: Intent) -> float:
    """
    Calculate confidence score for detected intent (0.0 to 1.0).
    
    Args:
        user_query: Original user query
        detected_intent: Detected intent type
        
    Returns:
        Confidence score between 0.0 and 1.0
    """
    text = user_query.lower()
    
    if detected_intent == "exhibitor_general":
        # Count exhibitor-related keywords
        exhibitor_keywords = ["exhibit", "exhibitor", "stand", "booth", "sponsor"]
        matches = sum(1 for kw in exhibitor_keywords if kw in text)
        return min(0.9, 0.3 + matches * 0.2)
    
    elif detected_intent == "events_near_me":
        # Check for location indicators
        location_patterns = ["near me", "in ", "around", "local", "upcoming"]
        matches = sum(1 for pattern in location_patterns if pattern in text)
        return min(0.9, 0.4 + matches * 0.15)
    
    elif detected_intent == "event_specific":
        # Check how well event name matches
        for event in EVENTS_CATALOGUE:
            name_parts = event["name"].lower().split()
            matches = sum(1 for part in name_parts if part in text and len(part) > 3)
            if matches >= 2:
                return min(0.95, 0.6 + matches * 0.1)
        return 0.5
    
    elif detected_intent == "general_easyfairs":
        # Default case, medium confidence
        return 0.6
    
    elif detected_intent == "out_of_scope":
        # Check strength of out-of-scope indicators
        out_of_scope_keywords = ["weather", "news", "recipe", "travel", "movie"]
        matches = sum(1 for kw in out_of_scope_keywords if kw in text)
        return min(0.9, 0.5 + matches * 0.2)
    
    return 0.5


def explain_intent(user_query: str) -> Dict[str, Any]:
    """
    Provide detailed explanation of intent detection for debugging.
    
    Args:
        user_query: User's input query
        
    Returns:
        Dictionary with intent details and reasoning
    """
    intent, metadata = detect_intent(user_query)
    confidence = get_intent_confidence(user_query, intent)
    
    explanation = {
        "query": user_query,
        "detected_intent": intent,
        "confidence": confidence,
        "metadata": metadata,
        "reasoning": []
    }
    
    text = user_query.lower()
    
    # Add reasoning based on detected patterns
    if intent == "exhibitor_general":
        exhibitor_words = [w for w in ["exhibit", "exhibitor", "stand", "booth", "sponsor"] if w in text]
        explanation["reasoning"].append(f"Found exhibitor keywords: {exhibitor_words}")
    
    elif intent == "events_near_me":
        if "near me" in text:
            explanation["reasoning"].append("Found 'near me' pattern")
        if "events in" in text:
            explanation["reasoning"].append("Found 'events in [location]' pattern")
        if metadata.get("country") or metadata.get("city"):
            explanation["reasoning"].append(f"Extracted location: {metadata}")
    
    elif intent == "event_specific":
        if metadata.get("event_name"):
            explanation["reasoning"].append(f"Matched event: {metadata['event_name']}")
    
    elif intent == "general_easyfairs":
        explanation["reasoning"].append("No specific patterns found, defaulting to general")
    
    elif intent == "out_of_scope":
        out_of_scope_words = [w for w in ["weather", "news", "recipe"] if w in text]
        if out_of_scope_words:
            explanation["reasoning"].append(f"Found out-of-scope keywords: {out_of_scope_words}")
    
    return explanation


if __name__ == "__main__":
    # Test intent detection with sample queries
    print("🧠 Testing Intent Detection")
    print("="*40)
    
    test_queries = [
        "What does Easyfairs do?",
        "How much does a stand cost?", 
        "Events near me",
        "Events in Belgium",
        "Tell me about Empack Brussels",
        "What's the weather like?",
        "How to exhibit at trade shows",
        "Upcoming events in Netherlands",
        "Security Essen event information"
    ]
    
    for query in test_queries:
        explanation = explain_intent(query)
        intent = explanation["detected_intent"]
        confidence = explanation["confidence"]
        
        print(f"\n📝 Query: '{query}'")
        print(f"🎯 Intent: {intent} (confidence: {confidence:.2f})")
        if explanation["metadata"]:
            print(f"📊 Metadata: {explanation['metadata']}")
        if explanation["reasoning"]:
            print(f"💡 Reasoning: {'; '.join(explanation['reasoning'])}")
        print("-" * 60)
    
    print(f"\n📈 Intent Detection Statistics:")
    intents = [explain_intent(q)["detected_intent"] for q in test_queries]
    for intent_type in ["general_easyfairs", "exhibitor_general", "events_near_me", "event_specific", "out_of_scope"]:
        count = intents.count(intent_type)
        print(f"  {intent_type}: {count}/{len(test_queries)} queries")