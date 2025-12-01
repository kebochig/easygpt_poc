"""
Multi-provider embedding system with fallbacks for EasyGPT POC
"""
import os
from typing import List
from langchain.embeddings.base import Embeddings


class MultiProviderEmbeddings(Embeddings):
    """Embedding provider with multiple fallback options."""
    
    def __init__(self):
        self.provider = None
        self.provider_name = None
        self._initialize_best_provider()
    
    def _initialize_best_provider(self):
        """Initialize the best available embedding provider."""
        
        # Try OpenAI first (preferred for consistency)
        # if self._try_openai():
        #     return
        
        # Try HuggingFace embeddings (free, no API key needed)
        if self._try_huggingface():
            return
        
        # Try sentence-transformers (local, no API key)
        if self._try_sentence_transformers():
            return
        
        # Final fallback: simple text-based embeddings
        self._use_simple_embeddings()
    
    def _try_openai(self) -> bool:
        """Try to initialize OpenAI embeddings."""
        try:
            from langchain_openai import OpenAIEmbeddings
            from app.core.config import OPENAI_API_KEY, EMBEDDING_MODEL
            
            if OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key-here":
                self.provider = OpenAIEmbeddings(model=EMBEDDING_MODEL, openai_api_key=OPENAI_API_KEY)
                
                # Test with a simple query
                test_embedding = self.provider.embed_query("test")
                if test_embedding and len(test_embedding) > 0:
                    self.provider_name = "OpenAI"
                    print("✅ EMBEDDINGS: Using OpenAI (high quality)")
                    return True
                
        except Exception as e:
            print(f"❌ EMBEDDINGS: OpenAI failed - {e}")
        
        return False
    
    def _try_huggingface(self) -> bool:
        """Try to initialize HuggingFace embeddings."""
        try:
            from langchain_community.embeddings import HuggingFaceEmbeddings
            
            # Use a lightweight model that downloads automatically
            self.provider = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            
            # Test embedding
            test_embedding = self.provider.embed_query("test")
            if test_embedding and len(test_embedding) > 0:
                self.provider_name = "HuggingFace"
                print("✅ EMBEDDINGS: Using HuggingFace/sentence-transformers (free, local)")
                return True
                
        except Exception as e:
            print(f"❌ EMBEDDINGS: HuggingFace failed - {e}")
        
        return False
    
    def _try_sentence_transformers(self) -> bool:
        """Try to use sentence-transformers directly."""
        try:
            import sentence_transformers
            from langchain_community.embeddings import SentenceTransformerEmbeddings
            
            self.provider = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
            
            # Test embedding
            test_embedding = self.provider.embed_query("test")
            if test_embedding and len(test_embedding) > 0:
                self.provider_name = "SentenceTransformers"
                print("✅ EMBEDDINGS: Using SentenceTransformers (local)")
                return True
                
        except Exception as e:
            print(f"❌ EMBEDDINGS: SentenceTransformers failed - {e}")
        
        return False
    
    def _use_simple_embeddings(self):
        """Use simple hash-based embeddings as final fallback."""
        print("⚠️ EMBEDDINGS: Using simple hash-based embeddings (limited functionality)")
        
        class SimpleEmbeddings(Embeddings):
            def embed_documents(self, texts: List[str]) -> List[List[float]]:
                embeddings = []
                for text in texts:
                    # Create a simple vector based on character frequencies
                    vector = [0.0] * 384  # Standard embedding dimension
                    
                    for i, char in enumerate(text.lower()[:384]):
                        if char.isalpha():
                            char_num = ord(char) - ord('a')
                            if 0 <= char_num < 26:
                                vector[char_num * 14 + i % 14] += 1.0
                    
                    # Normalize vector
                    magnitude = sum(x * x for x in vector) ** 0.5
                    if magnitude > 0:
                        vector = [x / magnitude for x in vector]
                    
                    embeddings.append(vector)
                
                return embeddings
            
            def embed_query(self, text: str) -> List[float]:
                return self.embed_documents([text])[0]
        
        self.provider = SimpleEmbeddings()
        self.provider_name = "Simple"
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents."""
        return self.provider.embed_documents(texts)
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a query."""
        return self.provider.embed_query(text)
    
    def get_provider_info(self) -> dict:
        """Get information about the current provider."""
        return {
            "provider": self.provider_name,
            "quality": "high" if self.provider_name == "OpenAI" else 
                      "medium" if self.provider_name in ["HuggingFace", "SentenceTransformers"] else "basic",
            "requires_internet": self.provider_name == "OpenAI",
            "requires_api_key": self.provider_name == "OpenAI"
        }


def get_embeddings():
    """Get the best available embedding provider."""
    return MultiProviderEmbeddings()


if __name__ == "__main__":
    # Test embedding providers
    print("🧪 Testing Embedding Providers")
    print("="*40)
    
    embeddings = get_embeddings()
    info = embeddings.get_provider_info()
    
    print(f"Provider: {info['provider']}")
    print(f"Quality: {info['quality']}")
    print(f"Internet required: {info['requires_internet']}")
    print(f"API key required: {info['requires_api_key']}")
    
    # Test embedding
    try:
        test_embedding = embeddings.embed_query("What does Easyfairs do?")
        print(f"✅ Test embedding successful: {len(test_embedding)} dimensions")
    except Exception as e:
        print(f"❌ Test embedding failed: {e}")