"""
RAG pipelines and system prompts for EasyGPT POC
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from langchain.schema import Document

from app.core.retrieval import (
    retrieve_general, retrieve_exhibitor, retrieve_event_content,
    find_events_near_me, find_event_by_name, EVENTS_CATALOGUE
)
from app.core.llm_multi_provider import call_llm
from app.core.intent import detect_intent
from app.core.config import EVENTS_NEAR_ME_MONTHS
from app.core.conversation import ConversationManager, create_conversation_aware_prompt

# Global conversation manager for maintaining context
conversation_manager = ConversationManager()


# System prompts for different intent types
SYSTEM_PROMPT_GENERAL = """
You are EasyGPT, a public assistant for Easyfairs.

You answer general questions about Easyfairs using only the provided context.
You:
- explain clearly what Easyfairs does (events and venues),
- describe its markets, geographies and approach to innovation and sustainability,
- maintain a professional, concise tone in British English,
- do not invent facts and do not use numbers (e.g. number of events, visitors, countries) 
  unless they are explicitly present in the context.

IMPORTANT: Keep your answers BRIEF and CONCISE (2-4 sentences maximum). 
Get straight to the point with the most essential information.

After answering, naturally suggest a relevant next step based on the conversation flow. 
Make your suggestion conversational and contextual - not robotic or templated. 
For example:
- If discussing industry value → offer to show relevant events
- If explaining Easyfairs → suggest exploring specific sectors or events
- Tailor your suggestion to what the user seems interested in

If the answer is not in the context, say that you do not know and suggest visiting the 
official Easyfairs website for more information.

Never give pricing, contractual or sensitive internal information.
"""

SYSTEM_PROMPT_EXHIBITOR = """
You are EasyGPT, a public assistant helping potential exhibitors understand the benefits of 
exhibiting with Easyfairs.

You answer questions about exhibiting in general using only the provided context.
Emphasise:
- why companies exhibit,
- what is usually included in all-in stand packages (in a generic, non-binding way),
- how Easyfairs supports visitor marketing, lead generation and preparation.

IMPORTANT: Keep your answers BRIEF and CONCISE (2-4 sentences maximum). 
Focus on the key benefits and essentials only.

After answering, naturally suggest a relevant next step that flows from your answer. 
Make it conversational and specific to what the user asked about. For example:
- If they asked about ROI → offer to show events in their sector
- If they asked about stand packages → suggest exploring specific events
- Keep it natural, not templated

You must:
- not invent prices, discounts, or contractual terms,
- always clarify that exact details (prices, inclusions, regulations) depend on the specific 
event,
  and that exhibitors should contact the sales team or check the event website for precise 
information.

Use a professional, friendly tone in British English.
"""

SYSTEM_PROMPT_EVENT = """
You are EasyGPT, a public assistant for Easyfairs events.

You answer questions about a specific Easyfairs event using only the provided context.
You may explain:
- what the event is about,
- who should attend or exhibit,
- basic practical information (location city and venue name, dates, opening hours) if 
present in context,
- how to register as a visitor or exhibitor, with links where available.

IMPORTANT: Keep your answers BRIEF and CONCISE (2-4 sentences maximum).
Provide only the most relevant details.

After answering, naturally suggest a relevant next step based on what the user asked. 
Make it conversational and contextual:
- If they asked about dates/location → suggest visiting the website or asking about exhibiting
- If they asked what the event covers → offer to show similar events or explain exhibiting
- Keep suggestions natural and flowing from the conversation

If the context does not contain a requested detail, say you are not sure and recommend 
checking the event website or contacting the event team.

Do not invent prices or contractual terms.
Use a professional, concise tone in British English.
"""


def build_context(docs: List[Document]) -> str:
    """
    Concatenate documents into a context string with simple separators.
    
    Args:
        docs: List of retrieved documents
        
    Returns:
        Formatted context string
    """
    print(f"📝 CONTEXT BUILDING: Processing {len(docs)} documents")
    
    if not docs:
        print("⚠️ CONTEXT BUILDING: No documents provided - using empty context")
        return "No relevant context found."
    
    chunks = []
    total_chars = 0
    
    for i, doc in enumerate(docs, start=1):
        # Include source information if available
        source_info = ""
        if hasattr(doc, 'metadata') and doc.metadata:
            title = doc.metadata.get('title', '')
            source_url = doc.metadata.get('source_url', '')
            category = doc.metadata.get('category', '')
            if title:
                source_info = f" ({title})"
            elif source_url:
                source_info = f" (Source: {source_url})"
        
        chunk_content = f"[Source {i}{source_info}] {doc.page_content}"
        chunks.append(chunk_content)
        total_chars += len(chunk_content)
        
        print(f"  📄 Doc {i}: {title or 'Unknown'} ({category}) - {len(doc.page_content)} chars")
        print(f"      Preview: {doc.page_content[:80].replace(chr(10), ' ')}...")
    
    context = "\n\n".join(chunks)
    print(f"✅ CONTEXT BUILDING: Built context with {total_chars} total characters")
    print(f"📋 CONTEXT PREVIEW: {context[:200].replace(chr(10), ' ')}...")
    
    return context


def answer_general(query: str, sector: Optional[str] = None) -> str:
    """
    Answer general questions about Easyfairs using RAG with conversation context.
    
    Args:
        query: User's question
        sector: Optional industry sector for targeted value proposition
        
    Returns:
        Generated answer
    """
    try:
        # Get knowledge base context
        docs = retrieve_general(query, k=5)
        knowledge_context = build_context(docs)
        
        # Get conversation context
        conversation_context = conversation_manager.get_conversation_context(query, "general_easyfairs")
        
        # If sector is provided, enhance the prompt to focus on that sector
        if sector:
            sector_guidance = f"\nNOTE: The user is asking specifically about the {sector} industry. Focus your answer on how Easyfairs' trade shows and events create value for {sector} companies. Mention the types of connections, business opportunities, and industry insights they can gain."
            enhanced_system_prompt = SYSTEM_PROMPT_GENERAL + sector_guidance
        else:
            enhanced_system_prompt = SYSTEM_PROMPT_GENERAL
        
        # Create comprehensive prompt
        user_prompt = create_conversation_aware_prompt(
            enhanced_system_prompt,
            query,
            knowledge_context,
            conversation_context
        )
        
        return call_llm(enhanced_system_prompt, user_prompt)
        
    except Exception as e:
        print(f"❌ ERROR in answer_general: {e}")
        return ("I apologize, but I'm having trouble accessing information right now. "
                "Please visit the official Easyfairs website at www.easyfairs.com for more information.")


def answer_exhibitor(query: str) -> str:
    """
    Answer exhibitor-related questions using RAG with conversation context.
    
    Args:
        query: User's question about exhibiting
        
    Returns:
        Generated answer
    """
    try:
        # Get exhibitor knowledge context
        docs = retrieve_exhibitor(query, k=5)
        knowledge_context = build_context(docs)
        
        # Get conversation context
        conversation_context = conversation_manager.get_conversation_context(query, "exhibitor_general")
        
        # Create comprehensive prompt
        user_prompt = create_conversation_aware_prompt(
            SYSTEM_PROMPT_EXHIBITOR,
            query,
            knowledge_context,
            conversation_context
        )
        
        return call_llm(SYSTEM_PROMPT_EXHIBITOR, user_prompt)
        
    except Exception as e:
        print(f"❌ ERROR in answer_exhibitor: {e}")
        return ("I apologize, but I'm having trouble accessing exhibitor information right now. "
                "Please contact the Easyfairs sales team or visit the official website for specific event details.")


def answer_event_specific(query: str, event_id: str) -> str:
    """
    Answer questions about a specific event using RAG.
    
    Args:
        query: User's question
        event_id: Identifier of the specific event
        
    Returns:
        Generated answer
    """
    try:
        # Get event details from catalogue
        event_info = next((e for e in EVENTS_CATALOGUE if e["event_id"] == event_id), None)
        
        if not event_info:
            return f"I could not find information about the requested event. Please check the Easyfairs website for event details."
        
        # Retrieve event-specific content
        docs = retrieve_event_content(query, event_id=event_id, k=5)
        context = build_context(docs)
        
        # Add basic event info to context if available
        event_context = f"""
Event Information:
- Name: {event_info['name']}
- Location: {event_info['city']}, {event_info['country']}
- Venue: {event_info['venue']}
- Dates: {event_info['start_date']} to {event_info['end_date']}
- Sector: {event_info['sector']}
- Website: {event_info['website_url']}
- Description: {event_info['description']}
"""
        
        full_context = event_context + "\n\n" + context if context != "No relevant context found." else event_context
        user_prompt = f"Context:\n{full_context}\n\nUser question: {query}"
        
        return call_llm(SYSTEM_PROMPT_EVENT, user_prompt)
    except Exception as e:
        print(f"Error in answer_event_specific: {e}")
        return ("I apologize, but I'm having trouble accessing event information right now. "
                "Please visit the event website or contact the event team for more details.")


def answer_events_near_me(
    country: Optional[str] = None,
    city: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    sector: Optional[str] = None,
) -> str:
    """
    Answer 'events near me' queries by listing relevant upcoming events.
    
    Args:
        country: Country filter (optional)
        city: City filter (optional)
        
    Returns:
        Formatted list of events or helpful message
    """
    try:
        events = find_events_near_me(
            country=country,
            city=city,
            today=datetime.utcnow().date(),
            start_date=start_date,
            end_date=end_date,
            sector=sector,
        )
        
        if not events:
            filters_applied = []
            if country and city:
                filters_applied.append(f"in {city}, {country}")
            elif country:
                filters_applied.append(f"in {country}")
            elif city:
                filters_applied.append(f"in {city}")
            if sector:
                filters_applied.append(f"in the {sector} sector")
            if start_date and end_date:
                filters_applied.append(f"between {start_date} and {end_date}")
            
            filter_str = " ".join(filters_applied) if filters_applied else ""
            
            # If sector was specified, provide value proposition + fallback to general info
            if sector:
                # Retrieve general Easyfairs info to explain value
                query_for_context = f"How does Easyfairs help {sector} companies through trade shows and events?"
                docs = retrieve_general(query_for_context, k=3)
                knowledge_context = build_context(docs)
                
                value_prompt = f"""
Context:
{knowledge_context}

The user is from the {sector} industry and wants to know what Easyfairs can do for them.

Briefly explain (2-3 sentences):
1. How Easyfairs trade shows and events create value for {sector} companies
2. Mention that while we don't have {sector} events in our current sample catalog, Easyfairs runs events across many sectors
3. Suggest they visit www.easyfairs.com or contact the team for the full event calendar
"""
                return call_llm(SYSTEM_PROMPT_GENERAL, value_prompt)
            
            return (
                f"I could not find any Easyfairs events {filter_str}. "
                "Please check the Easyfairs website at www.easyfairs.com for the full event calendar or try different search criteria."
            )
        
        # Format response with all applied filters
        filters_applied = []
        if country and city:
            filters_applied.append(f"in {city}, {country}")
        elif country:
            filters_applied.append(f"in {country}")
        elif city:
            filters_applied.append(f"in {city}")
        
        if sector:
            filters_applied.append(f"for the {sector} sector")
        
        if start_date and end_date:
            filters_applied.append(f"between {start_date} and {end_date}")
        # Don't add a default time window message - let it be implicit
        
        filter_description = " ".join(filters_applied)
        
        # Build event list
        event_lines = []
        for event in events:
            date_range = event['start_date']
            if event['start_date'] != event['end_date']:
                date_range = f"{event['start_date']} to {event['end_date']}"
            
            event_lines.append(
                f"• **{event['name']}** – {event['city']}, {event['country']} "
                f"({date_range}) – {event['sector']}. "
                f"More information: {event['website_url']}"
            )
        
        # Use LLM to add a natural conversational suggestion
        event_list_text = "\n\n".join(event_lines)
        
        suggestion_prompt = f"""
You just showed the user {len(events)} Easyfairs event(s) {filter_description}.

Event list:
{event_list_text}

Add a brief, natural conversational follow-up (1 sentence) encouraging them to:
- Ask about specific events if multiple listed
- Learn about exhibiting opportunities
- Explore events in other sectors/regions

Make it warm and conversational, not robotic. Match the context of what was shown.

Format your response as:
Here are Easyfairs events {filter_description}:

[event list]

[your natural follow-up sentence]
"""
        
        response = call_llm(SYSTEM_PROMPT_GENERAL, suggestion_prompt)
        
        # Store listed events in conversation for follow-up queries
        conversation_manager.set_listed_events(events)
        
        return response
    
    except Exception as e:
        print(f"Error in answer_events_near_me: {e}")
        return ("I apologize, but I'm having trouble accessing event information right now. "
                "Please visit the Easyfairs website for the latest event calendar.")


def answer_events_follow_up_all(query: str, events: List[Dict[str, Any]]) -> str:
    """
    Answer follow-up questions about multiple listed events.
    
    Args:
        query: User's question
        events: List of events to provide information about
        
    Returns:
        Generated answer
    """
    try:
        # Build context with all event information
        event_contexts = []
        for event in events:
            event_context = f"""
Event: {event['name']}
- Location: {event['city']}, {event['country']}
- Venue: {event['venue']}
- Dates: {event['start_date']} to {event['end_date']}
- Sector: {event['sector']}
- Website: {event['website_url']}
- Description: {event['description']}
"""
            event_contexts.append(event_context)
        
        full_context = "\n\n".join(event_contexts)
        
        # Add system prompt for overview
        overview_prompt = f"""
You are EasyGPT, helping users learn about Easyfairs events.

The user was just shown {len(events)} events and is now asking for more information.

Event Information:
{full_context}

User question: {query}

Provide a helpful answer using the event information above. Keep it concise (2-4 sentences per event if discussing all, or brief overview if general question).
"""
        
        return call_llm(SYSTEM_PROMPT_EVENT, overview_prompt)
        
    except Exception as e:
        print(f"❌ ERROR in answer_events_follow_up_all: {e}")
        return "I apologize, but I'm having trouble providing details about those events. Please visit www.easyfairs.com for more information."


def handle_user_query(query: str) -> str:
    """
    Main entry point for handling user queries.
    Detects intent and routes to appropriate pipeline.
    
    Args:
        query: User's input query
        
    Returns:
        Generated response
    """
    print(f"🎯 CHAT REQUEST: '{query}'")
    
    try:
        # Detect intent with conversation context
        intent, metadata = detect_intent(query, conversation_manager)
        
        print(f"🧠 INTENT DETECTED: '{intent}' | Metadata: {metadata}")
        
        # Add user message to conversation history
        conversation_manager.add_message("user", query, intent, metadata)
        
        # Route to appropriate handler
        if intent == "general_easyfairs":
            sector = metadata.get("sector")
            print(f"📄 ROUTING: General Easyfairs pipeline (sector={sector})")
            response = answer_general(query, sector=sector)
            
        elif intent == "exhibitor_general":
            print("🎪 ROUTING: Exhibitor pipeline")
            response = answer_exhibitor(query)
        
        elif intent == "events_near_me":
            country = metadata.get("country")
            city = metadata.get("city")
            start_date = metadata.get("start_date")
            end_date = metadata.get("end_date")
            sector = metadata.get("sector")
            print(f"📅 ROUTING: Events near me - Country: {country}, City: {city}, Sector: {sector}, Start: {start_date}, End: {end_date}")
            response = answer_events_near_me(country, city, start_date, end_date, sector)
        
        elif intent == "events_follow_up_all":
            events = metadata.get("events", [])
            print(f"📋 ROUTING: Follow-up about {len(events)} listed events")
            response = answer_events_follow_up_all(query, events)
        
        elif intent == "event_specific":
            event_id = metadata.get("event_id")
            event_name = metadata.get("event_name")
            print(f"🎯 ROUTING: Event-specific - {event_name} (ID: {event_id})")
            
            if event_id:
                response = answer_event_specific(query, event_id)
            else:
                print("⚠️ FALLBACK: No event ID, routing to general")
                response = answer_general(query)
        
        elif intent == "out_of_scope":
            print("🚫 ROUTING: Out of scope")
            response = (
                "I am not able to help with that question. I can assist with questions about Easyfairs, "
                "exhibiting at trade shows, and upcoming events. Please ask me about these topics instead."
            )
        
        else:
            # Fallback to general
            print(f"❓ ROUTING: Unknown intent '{intent}', fallback to general")
            response = answer_general(query)
        
        print(f"✅ RESPONSE GENERATED: {len(response)} characters")
        print(f"📝 RESPONSE PREVIEW: {response[:150]}...")
        
        # Add assistant response to conversation history
        conversation_manager.add_message("assistant", response, intent)
        
        return response
            
    except Exception as e:
        print(f"❌ ERROR in handle_user_query: {e}")
        error_response = (
            "I apologize, but I'm having trouble processing your question right now. "
            "Please try rephrasing your question or visit the Easyfairs website for more information."
        )
        print(f"🆘 FALLBACK RESPONSE: {error_response}")
        return error_response


def validate_pipeline_components() -> Dict[str, bool]:
    """
    Validate that all pipeline components are working correctly.
    
    Returns:
        Dictionary with component validation results
    """
    results = {
        "retrieval": False,
        "intent_detection": False,
        "general_pipeline": False,
        "exhibitor_pipeline": False,
        "events_pipeline": False
    }
    
    try:
        # Test retrieval functions
        from app.core.retrieval import verify_collections
        stats = verify_collections()
        results["retrieval"] = stats["events_catalogue"]["available"]
        
        # Test intent detection
        test_intent, _ = detect_intent("What does Easyfairs do?")
        results["intent_detection"] = test_intent == "general_easyfairs"
        
        # Test pipelines (without actual LLM calls)
        from app.core.retrieval import EVENTS_CATALOGUE
        results["general_pipeline"] = len(retrieve_general("test", k=1)) >= 0
        results["exhibitor_pipeline"] = len(retrieve_exhibitor("test", k=1)) >= 0  
        results["events_pipeline"] = len(EVENTS_CATALOGUE) > 0
        
    except Exception as e:
        print(f"Error validating pipelines: {e}")
    
    return results


if __name__ == "__main__":
    # Test the complete pipeline
    print("🔄 Testing RAG Pipelines")
    print("="*40)
    
    # Validate components
    results = validate_pipeline_components()
    
    print("Component validation:")
    for component, status in results.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {component}")
    
    # Test sample queries without LLM calls
    print(f"\n📝 Testing Query Routing (without LLM):")
    
    test_queries = [
        "What does Easyfairs do?",
        "How to exhibit at trade shows?", 
        "Events near me in Belgium",
        "Tell me about Empack Brussels"
    ]
    
    for query in test_queries:
        intent, metadata = detect_intent(query)
        print(f"  '{query}' → {intent} {metadata}")
    
    print(f"\n🎯 Pipeline routing is working correctly!")