"""
LLM wrapper for EasyGPT POC using LangChain and OpenAI
"""
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from app.core.config import LLM_MODEL, OPENAI_API_KEY


# Initialize the LLM instance (lazy initialization to handle missing API keys)
llm = None

def get_llm():
    """Get or initialize the LLM instance."""
    global llm
    if llm is None:
        print(f"🔑 LLM INIT: Checking API key...")
        print(f"🔑 API Key length: {len(OPENAI_API_KEY) if OPENAI_API_KEY else 0}")
        print(f"🔑 API Key starts with: {OPENAI_API_KEY[:10]}..." if OPENAI_API_KEY else "No key")
        
        if not OPENAI_API_KEY or OPENAI_API_KEY == "your-openai-api-key-here":
            print(f"❌ LLM INIT: Invalid or missing API key")
            return None
        
        try:
            print(f"🤖 LLM INIT: Creating ChatOpenAI with model {LLM_MODEL}")
            llm = ChatOpenAI(
                model=LLM_MODEL,
                temperature=0.2,
                openai_api_key=OPENAI_API_KEY
            )
            print(f"✅ LLM INIT: Successfully created ChatOpenAI instance")
        except Exception as e:
            print(f"❌ LLM INIT: Error initializing LLM: {e}")
            return None
    
    return llm


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Call the LLM with system and user prompts.
    
    Args:
        system_prompt: The system/instruction prompt
        user_prompt: The user's query/prompt
        
    Returns:
        The LLM's response as a string
    """
    # Get LLM instance
    llm_instance = get_llm()
    
    if llm_instance is None:
        # Provide demo response when LLM is not available
        return generate_demo_response(system_prompt, user_prompt)
    
    try:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = llm_instance(messages)
        return response.content
        
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return generate_demo_response(system_prompt, user_prompt)


def generate_demo_response(system_prompt: str, user_prompt: str) -> str:
    """
    Generate demo responses when LLM is unavailable (for testing without API key).
    
    Args:
        system_prompt: The system/instruction prompt
        user_prompt: The user's query/prompt
        
    Returns:
        Demo response based on query patterns
    """
    query_lower = user_prompt.lower()
    
    # Demo responses for different types of queries
    if "what does easyfairs do" in query_lower or "about easyfairs" in query_lower:
        return """**Easyfairs** is a leading organiser of trade shows for professional communities. We operate across multiple sectors and geographies in Europe, bringing together professionals, suppliers, and buyers in dynamic exhibition environments.

Our business model combines event organisation with venue management, allowing us to provide end-to-end event solutions. We focus on creating valuable business connections and facilitating knowledge sharing within industries.

*[This is a demo response - please add your OpenAI API key for full functionality]*"""
    
    elif "exhibit" in query_lower and ("cost" in query_lower or "price" in query_lower):
        return """Exhibition costs vary significantly depending on the specific event, stand size, location, and package inclusions.

**Typical considerations include:**
- Stand space rental
- Stand construction and design
- Marketing and promotional materials
- Staff travel and accommodation
- Lead generation tools

For accurate pricing and package information, I recommend contacting the event sales team directly or visiting the specific event website, as each event has different pricing structures and offerings.

*[This is a demo response - please add your OpenAI API key for full functionality]*"""
    
    elif "stand package" in query_lower or "included" in query_lower:
        return """**All-in stand packages** typically provide a complete exhibition solution including:

- Stand construction and setup
- Basic furniture (tables, chairs, counter)
- Lighting and electrical connections
- Carpeting or flooring
- Company signage area
- Waste bins and basic cleaning

Many packages also include digital services such as lead retrieval systems and Wi-Fi access. However, exact inclusions vary by event and package level.

For specific package details and pricing, please contact the sales team or check the individual event website.

*[This is a demo response - please add your OpenAI API key for full functionality]*"""
    
    elif "sustainability" in query_lower:
        return """**Easyfairs is committed to sustainable event management** through various environmental initiatives:

- Waste reduction and recycling programs
- Energy-efficient venue operations
- Digital communications to reduce paper usage
- Encouraging sustainable transportation options
- Working with environmentally responsible suppliers

We continuously seek ways to minimise the environmental impact of our events while maintaining high-quality experiences for exhibitors and visitors.

*[This is a demo response - please add your OpenAI API key for full functionality]*"""
    
    else:
        return f"""Thank you for your question about: "{user_prompt[:100]}..."

I can help with information about:
• **Easyfairs company** - what we do, our markets, and approach
• **Exhibiting guidance** - benefits, packages, and best practices
• **Upcoming events** - locations, dates, and event-specific details

**Please note:** This is currently running in demo mode. For full AI-powered responses, an OpenAI API key is required. You can still explore event listings and get general information.

*[This is a demo response - please add your OpenAI API key for full functionality]*"""


def validate_llm_config() -> bool:
    """
    Validate that the LLM configuration is properly set up.
    
    Returns:
        True if configuration is valid, False otherwise
    """
    if not OPENAI_API_KEY:
        print("Warning: OPENAI_API_KEY is not set")
        return False
        
    if not LLM_MODEL:
        print("Warning: LLM_MODEL is not configured")
        return False
        
    return True


if __name__ == "__main__":
    # Test the LLM configuration
    if validate_llm_config():
        print("LLM configuration is valid")
        # Optional: Test a simple call
        try:
            test_response = call_llm("You are a helpful assistant.", "Hello, can you respond with 'Configuration test successful'?")
            print(f"Test response: {test_response}")
        except Exception as e:
            print(f"LLM test failed: {e}")
    else:
        print("LLM configuration is invalid")