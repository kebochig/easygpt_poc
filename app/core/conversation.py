"""
Conversation management for EasyGPT POC
Handles conversation history and context building for smoother chat flows
"""
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ChatMessage:
    """Represents a single chat message."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    intent: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ConversationManager:
    """Manages conversation history and context for smooth chat flows."""
    
    def __init__(self, max_history_length: int = 10, max_context_tokens: int = 2000):
        self.messages: List[ChatMessage] = []
        self.max_history_length = max_history_length
        self.max_context_tokens = max_context_tokens
        self.last_listed_events: List[Dict[str, Any]] = []  # Track recently listed events
    
    def add_message(self, role: str, content: str, intent: str = None, metadata: Dict[str, Any] = None):
        """Add a message to the conversation history."""
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now(),
            intent=intent,
            metadata=metadata or {}
        )
        
        self.messages.append(message)
        
        # Keep history within limits
        if len(self.messages) > self.max_history_length:
            self.messages = self.messages[-self.max_history_length:]
        
        print(f"💬 CONVERSATION: Added {role} message ({len(content)} chars)")
        print(f"📝 CONVERSATION: History length now {len(self.messages)} messages")
    
    def get_conversation_context(self, current_query: str, current_intent: str) -> str:
        """
        Build conversation context from recent relevant messages.
        
        Args:
            current_query: Current user query
            current_intent: Detected intent for current query
            
        Returns:
            Formatted conversation context string
        """
        if not self.messages:
            return ""
        
        print(f"🧠 CONVERSATION: Building context for intent '{current_intent}'")
        
        # Get recent relevant messages
        relevant_messages = self._get_relevant_messages(current_intent, limit=6)
        
        if not relevant_messages:
            print("📝 CONVERSATION: No relevant previous messages found")
            return ""
        
        # Build context string
        context_lines = ["Previous conversation context:"]
        total_chars = 0
        
        for msg in relevant_messages:
            if total_chars > self.max_context_tokens:
                break
                
            role_prefix = "User" if msg.role == "user" else "Assistant"
            line = f"- {role_prefix}: {msg.content}"
            
            # Add relevant metadata context (e.g., sector discussed)
            if msg.metadata and msg.role == "user":
                metadata_notes = []
                if msg.metadata.get("sector"):
                    metadata_notes.append(f"sector: {msg.metadata['sector']}")
                if msg.metadata.get("country"):
                    metadata_notes.append(f"location: {msg.metadata['country']}")
                if metadata_notes:
                    line += f" [{', '.join(metadata_notes)}]"
            
            context_lines.append(line)
            total_chars += len(line)
        
        context = "\n".join(context_lines)
        print(f"📋 CONVERSATION: Built context with {len(relevant_messages)} messages ({total_chars} chars)")
        
        return context
    
    def _get_relevant_messages(self, current_intent: str, limit: int = 6) -> List[ChatMessage]:
        """Get recent messages relevant to current intent."""
        
        # Get last N messages (excluding system/welcome messages)
        recent_messages = [
            msg for msg in self.messages[-limit*2:] 
            if msg.content and not msg.content.startswith("Hello! I'm **EasyGPT**")
        ][-limit:]
        
        # For certain intents, prioritize messages with same intent
        if current_intent in ["event_specific", "exhibitor_general"]:
            same_intent_messages = [
                msg for msg in recent_messages 
                if msg.intent == current_intent
            ]
            
            # If we have same intent messages, prioritize them
            if same_intent_messages:
                other_messages = [
                    msg for msg in recent_messages 
                    if msg.intent != current_intent
                ]
                # Combine: recent same intent + other recent messages
                # Note: avoid using set() because ChatMessage is not hashable
                relevant = same_intent_messages[-3:] + other_messages[-3:]
                # Sort by timestamp and trim to the requested limit
                relevant_sorted = sorted(relevant, key=lambda x: x.timestamp)
                return relevant_sorted[-limit:]
        
        return recent_messages
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get summary statistics about the conversation."""
        if not self.messages:
            return {"total_messages": 0, "user_messages": 0, "assistant_messages": 0}
        
        user_count = sum(1 for msg in self.messages if msg.role == "user")
        assistant_count = sum(1 for msg in self.messages if msg.role == "assistant")
        
        # Get intent distribution
        intents = {}
        for msg in self.messages:
            if msg.intent:
                intents[msg.intent] = intents.get(msg.intent, 0) + 1
        
        return {
            "total_messages": len(self.messages),
            "user_messages": user_count,
            "assistant_messages": assistant_count,
            "intents": intents,
            "duration": (self.messages[-1].timestamp - self.messages[0].timestamp).total_seconds() if len(self.messages) > 1 else 0
        }
    
    def clear_history(self):
        """Clear conversation history."""
        self.messages = []
        self.last_listed_events = []
        print("🗑️ CONVERSATION: History cleared")
    
    def get_last_user_messages(self, count: int = 3) -> List[str]:
        """Get the last N user messages for context."""
        user_messages = [
            msg.content for msg in self.messages 
            if msg.role == "user"
        ]
        return user_messages[-count:]
    
    def has_discussed_topic(self, keywords: List[str]) -> bool:
        """Check if certain topics have been discussed recently."""
        recent_content = " ".join([
            msg.content.lower() for msg in self.messages[-6:]
        ])
        
        return any(keyword.lower() in recent_content for keyword in keywords)
    
    def set_listed_events(self, events: List[Dict[str, Any]]):
        """Store the list of events that were just shown to the user."""
        self.last_listed_events = events
        print(f"📋 CONVERSATION: Stored {len(events)} listed events for follow-up queries")
    
    def get_listed_events(self) -> List[Dict[str, Any]]:
        """Get the most recently listed events."""
        return self.last_listed_events
    
    def has_listed_events(self) -> bool:
        """Check if there are any recently listed events."""
        return len(self.last_listed_events) > 0
    
    def get_last_mentioned_sector(self) -> Optional[str]:
        """Get the most recently mentioned sector from conversation."""
        # Look through recent messages for sector metadata
        for msg in reversed(self.messages[-6:]):
            if msg.metadata and msg.metadata.get("sector"):
                sector = msg.metadata.get("sector")
                print(f"🔍 CONVERSATION: Found recent sector mention: {sector}")
                return sector
        return None
    
    def get_last_assistant_message(self) -> Optional[ChatMessage]:
        """Get the most recent assistant message."""
        for msg in reversed(self.messages):
            if msg.role == "assistant":
                return msg
        return None


def create_conversation_aware_prompt(
    system_prompt: str,
    current_query: str,
    knowledge_context: str,
    conversation_context: str
) -> str:
    """
    Create a comprehensive prompt with knowledge and conversation context.
    
    Args:
        system_prompt: Base system prompt
        current_query: Current user query
        knowledge_context: Retrieved knowledge from vector DB
        conversation_context: Previous conversation history
        
    Returns:
        Complete formatted prompt
    """
    prompt_parts = []
    
    # Add conversation context if available
    if conversation_context:
        prompt_parts.append(f"Conversation Context:\n{conversation_context}")
        prompt_parts.append("---")
    
    # Add knowledge context
    if knowledge_context and knowledge_context != "No relevant context found.":
        prompt_parts.append(f"Knowledge Base Context:\n{knowledge_context}")
        prompt_parts.append("---")
    
    # Add current query
    prompt_parts.append(f"Current User Question: {current_query}")
    
    # Instructions for using both contexts
    if conversation_context and knowledge_context:
        prompt_parts.append("\nInstructions: Answer the current question using the knowledge base context. If the conversation context helps provide continuity or clarify the user's intent, reference it appropriately. Maintain conversation flow while providing accurate information.")
    
    full_prompt = "\n\n".join(prompt_parts)
    
    print(f"📝 PROMPT BUILDING: Created comprehensive prompt ({len(full_prompt)} chars)")
    print(f"  💬 Conversation context: {'Yes' if conversation_context else 'No'}")
    print(f"  📚 Knowledge context: {'Yes' if knowledge_context and knowledge_context != 'No relevant context found.' else 'No'}")
    
    return full_prompt


if __name__ == "__main__":
    # Test conversation manager
    print("🧪 Testing Conversation Manager")
    print("="*40)
    
    conv = ConversationManager()
    
    # Simulate a conversation
    conv.add_message("user", "What does Easyfairs do?", "general_easyfairs")
    conv.add_message("assistant", "Easyfairs is a trade show organizer...", None)
    conv.add_message("user", "What events do you organize?", "general_easyfairs")
    conv.add_message("assistant", "We organize events across many sectors...", None)
    conv.add_message("user", "How much does exhibiting cost?", "exhibitor_general")
    
    # Test context building
    context = conv.get_conversation_context("Is there a discount for multiple events?", "exhibitor_general")
    print(f"\nContext for follow-up question:\n{context}")
    
    # Test summary
    summary = conv.get_conversation_summary()
    print(f"\nConversation summary: {summary}")