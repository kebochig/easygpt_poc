"""
Streamlit UI for EasyGPT POC with Easyfairs branding
"""
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[2]
sys.path.append(str(project_root))

import streamlit as st
from app.core.pipelines import handle_user_query
from app.core.startup import initialize_all_collections, check_system_health


# Initialize the system on first load
@st.cache_resource
def initialize_easygpt_system():
    """Initialize EasyGPT system once on app startup."""
    print("🚀 EASYGPT STARTUP: Initializing system...")
    
    # Run automatic initialization
    init_success = initialize_all_collections()
    health = check_system_health()
    
    return {
        "initialization_success": init_success,
        "system_health": health,
        "ready_for_use": init_success and health.get("collections", False)
    }


# Easyfairs Brand Colors and Styling (based on official logo)
# st0: #00B48D (teal), st1: #282561 (navy), st2: #007F54 (dark green), st3: #8DC63F (light green)
EASYFAIRS_COLORS = {
    "primary": "#282561",      # Brand navy
    "secondary": "#00B48D",    # Teal accent
    "accent": "#8DC63F",       # Light green highlight
    "success": "#007F54",      # Dark green (success)
    "warning": "#FFC107",      # Yellow for warnings
    "background": "#F5F7FA",   # Soft light background
    "text": "#1F2230",         # Dark text close to navy
    "light": "#FFFFFF"         # White
}

def apply_easyfairs_styling():
    """Apply Easyfairs brand styling to Streamlit app."""
    
    st.markdown(f"""
    <style>
    /* Main app styling */
    .main .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 900px;
    }}
    
    body {{
        background-color: {EASYFAIRS_COLORS['background']};
        color: {EASYFAIRS_COLORS['text']};
        font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    
    /* Header wrapper */
    .main-header {{
        background: linear-gradient(135deg, {EASYFAIRS_COLORS['primary']} 0%, {EASYFAIRS_COLORS['secondary']} 60%, {EASYFAIRS_COLORS['accent']} 100%);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        display: flex;
        align-items: center;
        gap: 1.75rem;
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.12);
    }}

    .main-header-logo {{
        display: flex;
        align-items: center;
        justify-content: center;
        background-color: rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 0.5rem 0.75rem;
    }}

    .main-header-logo img {{
        max-height: 40px;
        width: auto;
        display: block;
    }}

    .main-header-text h1 {{
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
    }}

    .main-header-text h3 {{
        margin: 0.2rem 0 0.4rem 0;
        font-size: 1.1rem;
        font-weight: 500;
        opacity: 0.95;
    }}

    .main-header-text p {{
        margin: 0;
        font-size: 0.95rem;
        opacity: 0.9;
    }}
    
    /* Chat message styling */
    .stChatMessage[data-testid="chat-message-user"] {{
        background-color: {EASYFAIRS_COLORS['light']};
        border-left: 4px solid {EASYFAIRS_COLORS['secondary']};
        border-radius: 6px;
    }}
    
    .stChatMessage[data-testid="chat-message-assistant"] {{
        background-color: {EASYFAIRS_COLORS['light']};
        border-left: 4px solid {EASYFAIRS_COLORS['accent']};
        border-radius: 6px;
    }}
    
    /* Input styling */
    .stChatInput > div > div > div > div {{
        border-color: {EASYFAIRS_COLORS['secondary']};
        box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.03);
    }}
    
    /* Button styling */
    .stButton > button {{
        background-color: {EASYFAIRS_COLORS['primary']};
        color: white;
        border: 2px solid {EASYFAIRS_COLORS['primary']};
        border-radius: 999px;
        padding: 0.35rem 0.9rem;
        font-weight: 500;
        letter-spacing: 0.01em;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease-in-out;
    }}
    
    .stButton > button:hover {{
        background-color: {EASYFAIRS_COLORS['secondary']};
        border-color: {EASYFAIRS_COLORS['secondary']};
    }}
    
    /* Sidebar styling (outer container classes may vary by Streamlit version) */
    section[data-testid="stSidebar"] > div {{
        background-color: {EASYFAIRS_COLORS['background']};
        border-right: 1px solid rgba(40, 37, 97, 0.08);
        color: {EASYFAIRS_COLORS['primary']};
    }}

    section[data-testid="stSidebar"] * {{
        color: {EASYFAIRS_COLORS['primary']} !important;
    }}
    
    /* Success/info boxes */
    .stSuccess {{
        background-color: {EASYFAIRS_COLORS['success']} !important;
    }}
    
    .stInfo {{
        background-color: {EASYFAIRS_COLORS['primary']} !important;
    }}
    
    .stWarning {{
        background-color: {EASYFAIRS_COLORS['warning']} !important;
    }}
    
    /* Footer styling */
    .footer {{
        background-color: {EASYFAIRS_COLORS['light']};
        padding: 1rem 1.25rem;
        margin-top: 2rem;
        border-radius: 10px;
        text-align: center;
        color: {EASYFAIRS_COLORS['text']};
        font-size: 0.9rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
    }}
    </style>
    """, unsafe_allow_html=True)


def create_header():
    """Create the main header with Easyfairs branding and logo."""

    col_logo, col_text = st.columns([1, 3])

    with col_logo:
        st.image(str(project_root / "logo-easyfairs.svg"), use_column_width=True)

    with col_text:
        st.markdown("### Public EasyGPT")
        st.markdown("**Easyfairs Public Assistant**")
        # st.markdown("Ask me about Easyfairs, exhibiting, or upcoming events near you.")


def create_sidebar():
    """Create sidebar with information and navigation."""
    
    with st.sidebar:
        st.markdown("### 📚 What I Can Help With")
        
        st.markdown("""
        **🏢 General Easyfairs Questions**
        - What does Easyfairs do?
        - Company information
        - Sustainability initiatives
        - Career opportunities
        
        **🎪 Exhibiting Information**
        - Why exhibit at trade shows?
        - Stand packages and benefits
        - Lead generation tips
        - ROI measurement
        
        **📅 Events & Calendar**
        - Events near me
        - Specific event information
        - Upcoming dates and locations
        """)
        
        st.markdown("---")
        
        st.markdown("### 🌍 Event Coverage")
        
        # Show some statistics
        try:
            from app.core.retrieval import get_all_countries, get_all_sectors
            countries = get_all_countries()
            sectors = get_all_sectors()
            
            st.write(f"📍 **{len(countries)} Countries**")
            st.write(f"🏭 **{len(sectors)} Industry Sectors**")
            
            with st.expander("View Countries"):
                for country in countries:
                    st.write(f"• {country}")
            
            with st.expander("View Sectors"):
                for sector in sectors[:8]:  # Show first 8
                    st.write(f"• {sector}")
                if len(sectors) > 8:
                    st.write(f"... and {len(sectors) - 8} more")
                    
        except Exception as e:
            st.write("Event data loading...")
        
        st.markdown("---")
        
        st.markdown("""
        ### ⚠️ Important Notice
        This is a **proof of concept** and not legally or commercially binding.
        
        For official information:
        - Visit [easyfairs.com](https://www.easyfairs.com)
        - Contact the Easyfairs team
        """)


def create_footer():
    """Create footer with disclaimer and branding."""
    
    st.markdown(f"""
    <div class="footer">
        <strong>Public EasyGPT</strong> | 
        Powered by AI | 
        <a href="https://www.easyfairs.com" target="_blank" style="color: {EASYFAIRS_COLORS['primary']};">
            Visit Easyfairs.com
        </a>
        <br>
        <small>This is a proof of concept demonstration. All information should be verified through official channels.</small>
    </div>
    """, unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables."""
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": """Hello! I'm **EasyGPT**, your Easyfairs assistant. 

I can help you with:
\n • **General questions** about Easyfairs company and services
\n • **Exhibiting information** - benefits, packages, and preparation tips  
\n • **Upcoming events** - find events near you or get specific event details

What would you like to know?"""
            }
        ]
    
    if "query_count" not in st.session_state:
        st.session_state.query_count = 0


def display_chat_history():
    """Display the chat message history."""
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_user_input():
    """Handle new user input and generate response."""
    
    # Chat input
    if prompt := st.chat_input("Type your question here..."):
        # Increment query counter
        st.session_state.query_count += 1
        
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Call the main pipeline
                    response = handle_user_query(prompt)
                    
                    # Display response
                    st.markdown(response)
                    
                    # Add to history
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                except Exception as e:
                    error_message = ("I apologize, but I'm experiencing technical difficulties. "
                                   "Please try again or visit the official Easyfairs website for assistance.")
                    st.error(f"Error: {str(e)}")
                    st.markdown(error_message)
                    
                    # Add error response to history
                    st.session_state.messages.append({"role": "assistant", "content": error_message})


def create_sample_queries():
    """Create quick-access sample queries."""
    
    st.markdown("### 💭 Try These Sample Questions")
    
    sample_queries = [
        "What does Easyfairs do?",
        "Benefits of exhibiting at trade shows",
        "Events near me in Belgium", 
        "Tell me about Empack Brussels 2025"
    ]
    
    cols = st.columns(2)
    
    for i, query in enumerate(sample_queries):
        col = cols[i % 2]
        
        with col:
            if st.button(query, key=f"sample_{i}"):
                # Add the sample query as user input
                st.session_state.messages.append({"role": "user", "content": query})
                
                # Generate response
                with st.spinner("Processing..."):
                    try:
                        response = handle_user_query(query)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        error_msg = "I apologize, but I'm having trouble processing that request."
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
                
                # Rerun to show the new messages
                st.rerun()


def main():
    """Main Streamlit app function."""
    
    # Page configuration
    st.set_page_config(
        page_title="EasyGPT - Easyfairs Assistant",
        page_icon="🎪",
        layout="centered",
        initial_sidebar_state="expanded",
        menu_items={
            'Get help': 'https://www.easyfairs.com',
            'About': "EasyGPT POC - Easyfairs Public Assistant"
        }
    )
    
    # Apply styling
    apply_easyfairs_styling()
    
    # Initialize session
    initialize_session()
    
    # Create header
    create_header()
    
    # Create sidebar
    create_sidebar()
    
    # Main chat interface
    st.markdown("### 💬 Chat")
    
    # Display chat history
    display_chat_history()
    
    # Handle new input
    handle_user_input()
    
    # Show sample queries if no conversation yet
    if len(st.session_state.messages) <= 1:
        st.markdown("---")
        create_sample_queries()
    
    # Footer
    # create_footer()
    
    # Debug info (only show in development)
    # with st.expander("Debug Information", expanded=False):
    #     st.write(f"**Query Count:** {st.session_state.query_count}")
    #     st.write(f"**Messages:** {len(st.session_state.messages)}")
        
    #     if st.button("Clear Chat History"):
    #         st.session_state.messages = [st.session_state.messages[0]]  # Keep welcome message
    #         st.session_state.query_count = 0
    #         st.rerun()


if __name__ == "__main__":
    main()