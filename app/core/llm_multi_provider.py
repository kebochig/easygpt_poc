"""
Multi-provider LLM module with OpenAI, OpenRouter fallbacks, and comprehensive logging
"""
import os
import requests
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from app.core.config import (
    OPENAI_API_KEY, LLM_MODEL, 
    OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_MODEL,
    LLM_PROVIDERS
)


class MultiProviderLLM:
    """LLM manager that supports multiple providers with fallback logic."""
    
    def __init__(self):
        self.providers = {}
        self.app_name = "EasyGPT-POC"
        self.app_url = "https://github.com/easyfairs/easygpt-poc"
    
    def _init_openai(self) -> bool:
        """Initialize OpenAI provider."""
        print("🔧 LLM INIT: Attempting OpenAI...")
        
        if not OPENAI_API_KEY or OPENAI_API_KEY == "your-openai-api-key-here":
            print("❌ OpenAI: No valid API key")
            return False
        
        try:
            self.providers["openai"] = ChatOpenAI(
                model=LLM_MODEL,
                temperature=0.2,
                openai_api_key=OPENAI_API_KEY
            )
            print(f"✅ OpenAI: Initialized with {LLM_MODEL}")
            return True
            
        except Exception as e:
            print(f"❌ OpenAI: Initialization failed - {e}")
            return False
    
    def _init_openrouter(self) -> bool:
        """Initialize OpenRouter provider."""
        print("🔧 LLM INIT: Attempting OpenRouter...")
        
        if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == "your-openrouter-api-key-here":
            print("❌ OpenRouter: No valid API key")
            return False
        
        try:
            # OpenRouter uses OpenAI-compatible interface
            self.providers["openrouter"] = ChatOpenAI(
                model=OPENROUTER_MODEL,
                temperature=0.2,
                openai_api_key=OPENROUTER_API_KEY,
                openai_api_base=OPENROUTER_BASE_URL,
                default_headers={
                    "HTTP-Referer": self.app_url,
                    "X-Title": self.app_name,
                }
            )
            print(f"✅ OpenRouter: Initialized with {OPENROUTER_MODEL}")
            return True
            
        except Exception as e:
            print(f"❌ OpenRouter: Initialization failed - {e}")
            return False
    
    def _call_openrouter_direct(self, system_prompt: str, user_prompt: str) -> str:
        """Direct HTTP call to OpenRouter API as backup."""
        print("🔧 LLM CALL: Trying OpenRouter direct HTTP...")
        
        if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == "your-openrouter-api-key-here":
            print("❌ OpenRouter Direct: No API key")
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "HTTP-Referer": self.app_url,
                "X-Title": self.app_name,
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": OPENROUTER_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.2,
                "max_tokens": 1000
            }
            
            response = requests.post(
                f"{OPENROUTER_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                print(f"✅ OpenRouter Direct: Success ({len(content)} chars)")
                return content
            else:
                print(f"❌ OpenRouter Direct: HTTP {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ OpenRouter Direct: Error - {e}")
            return None
    
    def call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call LLM with provider fallback logic and comprehensive logging.
        
        Args:
            system_prompt: System/instruction prompt
            user_prompt: User's query
            
        Returns:
            Generated response
        """
        print(f"🎯 LLM CALL: Query '{user_prompt[:60]}...'")
        print(f"🔄 LLM CALL: Trying providers in order: {LLM_PROVIDERS}")
        
        for provider in LLM_PROVIDERS:
            print(f"\n🔧 LLM CALL: Attempting provider '{provider}'...")
            
            if provider == "openai":
                if "openai" not in self.providers:
                    if not self._init_openai():
                        continue
                
                try:
                    messages = [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=user_prompt)
                    ]
                    response = self.providers["openai"](messages)
                    result = response.content
                    print(f"✅ OpenAI: Success ({len(result)} chars)")
                    return result
                    
                except Exception as e:
                    print(f"❌ OpenAI: Call failed - {e}")
                    continue
            
            elif provider == "openrouter":
                if "openrouter" not in self.providers:
                    if not self._init_openrouter():
                        # Try direct HTTP as backup
                        result = self._call_openrouter_direct(system_prompt, user_prompt)
                        if result:
                            return result
                        continue
                
                try:
                    messages = [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=user_prompt)  
                    ]
                    response = self.providers["openrouter"](messages)
                    result = response.content
                    print(f"✅ OpenRouter: Success ({len(result)} chars)")
                    return result
                    
                except Exception as e:
                    print(f"❌ OpenRouter: Call failed - {e}")
                    # Try direct HTTP as backup
                    result = self._call_openrouter_direct(system_prompt, user_prompt)
                    if result:
                        return result
                    continue
            
            elif provider == "demo":
                print("🎭 Demo Mode: Generating demo response...")
                from app.core.llm import generate_demo_response
                result = generate_demo_response(system_prompt, user_prompt)
                print(f"✅ Demo Mode: Generated ({len(result)} chars)")
                return result
        
        # Final fallback
        print("❌ LLM CALL: All providers failed, using final fallback")
        return ("I apologize, but I'm currently unable to generate a response. "
                "Please try again later or visit the Easyfairs website for assistance.")


# Global instance
multi_llm = MultiProviderLLM()


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Main LLM call function with multi-provider support.
    
    Args:
        system_prompt: System/instruction prompt
        user_prompt: User's query
        
    Returns:
        Generated response
    """
    return multi_llm.call_llm(system_prompt, user_prompt)


def validate_llm_config() -> dict:
    """
    Validate LLM configuration and return status of all providers.
    
    Returns:
        Dictionary with provider validation results
    """
    status = {
        "openai": {"available": False, "reason": ""},
        "openrouter": {"available": False, "reason": ""},
        "demo": {"available": True, "reason": "Always available"}
    }
    
    # Check OpenAI
    if OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key-here":
        try:
            test_llm = ChatOpenAI(
                model=LLM_MODEL,
                temperature=0.2,
                openai_api_key=OPENAI_API_KEY
            )
            status["openai"]["available"] = True
            status["openai"]["reason"] = "API key valid"
        except Exception as e:
            status["openai"]["reason"] = f"Error: {e}"
    else:
        status["openai"]["reason"] = "No API key"
    
    # Check OpenRouter
    if OPENROUTER_API_KEY and OPENROUTER_API_KEY != "your-openrouter-api-key-here":
        try:
            test_llm = ChatOpenAI(
                model=OPENROUTER_MODEL,
                temperature=0.2,
                openai_api_key=OPENROUTER_API_KEY,
                openai_api_base=OPENROUTER_BASE_URL
            )
            status["openrouter"]["available"] = True
            status["openrouter"]["reason"] = "API key valid"
        except Exception as e:
            status["openrouter"]["reason"] = f"Error: {e}"
    else:
        status["openrouter"]["reason"] = "No API key"
    
    return status


if __name__ == "__main__":
    # Test multi-provider LLM
    print("🧪 Testing Multi-Provider LLM")
    print("="*40)
    
    # Check configuration
    status = validate_llm_config()
    
    for provider, info in status.items():
        icon = "✅" if info["available"] else "❌"
        print(f"{icon} {provider}: {info['reason']}")
    
    # Test call
    print(f"\n🔧 Testing LLM call...")
    response = call_llm(
        "You are a helpful assistant for Easyfairs.", 
        "What does Easyfairs do?"
    )
    
    print(f"📤 Response: {response[:200]}...")