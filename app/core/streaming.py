"""
Streaming support for LLM responses in EasyGPT POC.
"""
from app.core.llm_multi_provider import multi_llm
from app.core.pipelines import (
    retrieve_general,
    retrieve_exhibitor,
    retrieve_event_content,
    build_context,
    conversation_manager,
    SYSTEM_PROMPT_GENERAL,
    SYSTEM_PROMPT_EXHIBITOR,
    SYSTEM_PROMPT_EVENT,
    EVENTS_CATALOGUE,
)
from app.core.conversation import create_conversation_aware_prompt


def stream_llm_response(system_prompt: str, user_prompt: str):
    """Stream LLM response chunks.
    
    Yields text chunks from the LLM as they arrive.
    Falls back to word-by-word streaming of full response if streaming not supported.
    """
    try:
        # Try to stream from OpenAI/OpenRouter
        if "openai" in multi_llm.providers:
            llm = multi_llm.providers["openai"]
            from langchain.schema import SystemMessage, HumanMessage
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            for chunk in llm.stream(messages):
                if hasattr(chunk, "content") and chunk.content:
                    yield chunk.content
            return
        
        elif "openrouter" in multi_llm.providers:
            llm = multi_llm.providers["openrouter"]
            from langchain.schema import SystemMessage, HumanMessage
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            for chunk in llm.stream(messages):
                if hasattr(chunk, "content") and chunk.content:
                    yield chunk.content
            return
        
        # Fallback: call regular LLM and simulate streaming
        from app.core.llm_multi_provider import call_llm
        response = call_llm(system_prompt, user_prompt)
        for word in response.split():
            yield word + " "
    
    except Exception as e:
        print(f"❌ Stream error: {e}, falling back to regular call")
        from app.core.llm_multi_provider import call_llm
        response = call_llm(system_prompt, user_prompt)
        for word in response.split():
            yield word + " "


SYSTEM_PROMPT_QUICK = """
You are EasyGPT, a public assistant for Easyfairs.

Provide a BRIEF, CONCISE answer (2-3 sentences max) using only the provided context.
Focus on the key facts the user needs. Be direct and to the point.
Use professional British English.

Do not invent facts or provide information not in the context.
"""


def answer_general_quick_stream(query: str):
    """Stream a quick, concise answer for sample queries."""
    try:
        # Use fewer docs and simpler prompt for speed
        docs = retrieve_general(query, k=3)
        knowledge_context = build_context(docs)
        
        # Skip conversation context for speed
        user_prompt = f"Context:\n{knowledge_context}\n\nUser question: {query}\n\nProvide a brief answer (2-3 sentences)."
        
        full_response = ""
        for chunk in stream_llm_response(SYSTEM_PROMPT_QUICK, user_prompt):
            full_response += chunk
            yield chunk
        
        conversation_manager.add_message("assistant", full_response, "general_easyfairs")
        
    except Exception as e:
        print(f"❌ ERROR in answer_general_quick_stream: {e}")
        yield "I apologize, but I'm having trouble accessing information right now. "
        yield "Please visit www.easyfairs.com for more information."


def answer_general_stream(query: str, sector: str = None):
    """Stream answer for general Easyfairs questions.
    
    Args:
        query: User's question
        sector: Optional industry sector for targeted value proposition
    """
    try:
        docs = retrieve_general(query, k=5)
        knowledge_context = build_context(docs)
        conversation_context = conversation_manager.get_conversation_context(query, "general_easyfairs")
        
        # If sector is provided, enhance the prompt
        if sector:
            sector_guidance = f"\nNOTE: The user is asking specifically about the {sector} industry. Focus your answer on how Easyfairs' trade shows and events create value for {sector} companies. Mention the types of connections, business opportunities, and industry insights they can gain."
            enhanced_system_prompt = SYSTEM_PROMPT_GENERAL + sector_guidance
        else:
            enhanced_system_prompt = SYSTEM_PROMPT_GENERAL
        
        user_prompt = create_conversation_aware_prompt(
            enhanced_system_prompt, query, knowledge_context, conversation_context
        )
        
        full_response = ""
        for chunk in stream_llm_response(enhanced_system_prompt, user_prompt):
            full_response += chunk
            yield chunk
        
        conversation_manager.add_message("assistant", full_response, "general_easyfairs")
        
    except Exception as e:
        print(f"❌ ERROR in answer_general_stream: {e}")
        yield "I apologize, but I'm having trouble accessing information right now. "
        yield "Please visit the official Easyfairs website at www.easyfairs.com for more information."


def answer_exhibitor_stream(query: str):
    """Stream answer for exhibitor questions."""
    try:
        docs = retrieve_exhibitor(query, k=5)
        knowledge_context = build_context(docs)
        conversation_context = conversation_manager.get_conversation_context(query, "exhibitor_general")
        user_prompt = create_conversation_aware_prompt(
            SYSTEM_PROMPT_EXHIBITOR, query, knowledge_context, conversation_context
        )
        
        full_response = ""
        for chunk in stream_llm_response(SYSTEM_PROMPT_EXHIBITOR, user_prompt):
            full_response += chunk
            yield chunk
        
        conversation_manager.add_message("assistant", full_response, "exhibitor_general")
        
    except Exception as e:
        print(f"❌ ERROR in answer_exhibitor_stream: {e}")
        yield "I apologize, but I'm having trouble accessing exhibitor information right now. "
        yield "Please contact the Easyfairs sales team or visit the official website for specific event details."


def answer_event_specific_stream(query: str, event_id: str):
    """Stream answer for specific event questions."""
    try:
        event_info = next((e for e in EVENTS_CATALOGUE if e["event_id"] == event_id), None)
        
        if not event_info:
            yield "I could not find information about the requested event. "
            yield "Please check the Easyfairs website for event details."
            return
        
        docs = retrieve_event_content(query, event_id=event_id, k=5)
        context = build_context(docs)
        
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
        
        full_response = ""
        for chunk in stream_llm_response(SYSTEM_PROMPT_EVENT, user_prompt):
            full_response += chunk
            yield chunk
        
        conversation_manager.add_message("assistant", full_response, "event_specific")
        
    except Exception as e:
        print(f"❌ ERROR in answer_event_specific_stream: {e}")
        yield "I apologize, but I'm having trouble accessing event information right now. "
        yield "Please visit the event website or contact the event team for more details."


def answer_events_follow_up_all_stream(query: str, events):
    """Stream answer for follow-up questions about multiple events."""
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
        
        overview_prompt = f"""
You are EasyGPT, helping users learn about Easyfairs events.

The user was just shown {len(events)} events and is now asking for more information.

Event Information:
{full_context}

User question: {query}

Provide a helpful answer using the event information above. Keep it concise (2-4 sentences per event if discussing all, or brief overview if general question).
"""
        
        full_response = ""
        for chunk in stream_llm_response(SYSTEM_PROMPT_EVENT, overview_prompt):
            full_response += chunk
            yield chunk
        
        conversation_manager.add_message("assistant", full_response, "events_follow_up_all")
        
    except Exception as e:
        print(f"❌ ERROR in answer_events_follow_up_all_stream: {e}")
        yield "I apologize, but I'm having trouble providing details about those events. "
        yield "Please visit www.easyfairs.com for more information."


def handle_user_query_stream(query: str, quick_mode: bool = False):
    """Stream response for user query after intent detection.
    
    Args:
        query: User's question
        quick_mode: If True, use a more concise response style
    """
    from app.core.intent import detect_intent
    from app.core.pipelines import handle_user_query
    
    print(f"🎯 CHAT REQUEST (STREAM): '{query}' (quick_mode={quick_mode})")
    
    try:
        intent, metadata = detect_intent(query, conversation_manager)
        print(f"🧠 INTENT DETECTED: '{intent}' | Metadata: {metadata}")
        conversation_manager.add_message("user", query, intent, metadata)
        
        if intent == "general_easyfairs":
            sector = metadata.get("sector")
            print(f"📄 ROUTING: General Easyfairs pipeline (streaming, sector={sector})")
            if quick_mode:
                yield from answer_general_quick_stream(query)
            else:
                yield from answer_general_stream(query, sector=sector)
        
        elif intent == "exhibitor_general":
            print("🎪 ROUTING: Exhibitor pipeline (streaming)")
            if quick_mode:
                yield from answer_general_quick_stream(query)  # Use quick for sample queries
            else:
                yield from answer_exhibitor_stream(query)
        
        elif intent == "event_specific":
            event_id = metadata.get("event_id")
            event_name = metadata.get("event_name")
            print(f"🎯 ROUTING: Event-specific (streaming) - {event_name}")
            
            if event_id:
                yield from answer_event_specific_stream(query, event_id)
            else:
                yield "I couldn't identify the specific event you're asking about. "
                yield "Please provide more details or visit the Easyfairs website."
        
        elif intent == "greeting":
            # Handle greetings with a friendly, natural response
            greeting_type = metadata.get("greeting_type", "hello")
            print(f"👋 ROUTING: Greeting (type={greeting_type})")
            import random
            
            if greeting_type == "thanks":
                gratitude_responses = [
                    "You're very welcome! Happy to help. Is there anything else you'd like to know about Easyfairs events or exhibiting opportunities?",
                    "My pleasure! Glad I could assist. Feel free to ask if you'd like to explore more events or learn about exhibiting with us.",
                    "You're welcome! I'm here anytime you need. Would you like to discover upcoming events in your industry or learn about the benefits of exhibiting?",
                    "Happy to help! If you'd like, I can show you upcoming events, explain exhibiting options, or tell you more about how Easyfairs supports your industry."
                ]
                yield random.choice(gratitude_responses)
            
            elif greeting_type == "goodbye":
                farewell_responses = [
                    "Goodbye! Feel free to come back anytime you need information about Easyfairs events. Have a great day!",
                    "Thanks for chatting! Visit www.easyfairs.com for more information, or come back here anytime. Take care!",
                    "See you later! Remember, I'm here whenever you need help exploring Easyfairs events or exhibiting opportunities. All the best!",
                    "Take care! Don't hesitate to return if you have more questions about events or exhibiting. Have a wonderful day!"
                ]
                yield random.choice(farewell_responses)
            
            else:  # hello
                hello_responses = [
                    "Hi there! Great to connect with you. I can help you discover Easyfairs events, learn about exhibiting, or understand how we support your industry. What interests you?",
                    "Hello! Thanks for reaching out. I'm here to help you explore upcoming trade shows, find events in your sector, or learn about exhibiting opportunities. What would you like to know?",
                    "Hey! Good to hear from you. Whether you want to find events, learn about exhibiting, or understand Easyfairs' value for your business, I'm here to help. What's on your mind?",
                    "Hi! Welcome to EasyGPT. I can show you upcoming events, explain exhibiting benefits, or help you discover how Easyfairs connects businesses in your industry. How can I assist?"
                ]
                yield random.choice(hello_responses)
        
        elif intent == "events_follow_up_all":
            events = metadata.get("events", [])
            print(f"📋 ROUTING: Follow-up about {len(events)} listed events (streaming)")
            yield from answer_events_follow_up_all_stream(query, events)
        
        elif intent == "events_near_me":
            # Events near me doesn't need streaming (just lists events)
            print(f"📅 ROUTING: Events near me (non-streaming)")
            print(f"📊 METADATA RECEIVED: {metadata}")
            from app.core.pipelines import answer_events_near_me
            country = metadata.get("country")
            city = metadata.get("city")
            start_date = metadata.get("start_date")
            end_date = metadata.get("end_date")
            sector = metadata.get("sector")
            print(f"🔍 EXTRACTED PARAMS: country={country}, city={city}, sector={sector}, dates={start_date} to {end_date}")
            response = answer_events_near_me(country, city, start_date, end_date, sector)
            # Yield line by line for smoother display
            for line in response.split("\n"):
                yield line + "\n"
        
        else:
            # Out of scope or unknown
            print(f"🚫 ROUTING: {intent} (fallback)")
            response = handle_user_query(query)
            for word in response.split():
                yield word + " "
                
    except Exception as e:
        print(f"❌ ERROR in handle_user_query_stream: {e}")
        yield "I apologize, but I'm having trouble processing your question right now. "
        yield "Please try rephrasing your question or visit the Easyfairs website for more information."
