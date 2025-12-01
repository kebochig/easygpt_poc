"""
Streamlit UI for EasyGPT POC with Enhanced Easyfairs Branding
Professional design inspired by easyfairs.com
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


# Easyfairs Brand Colors (updated based on website analysis)
EASYFAIRS_COLORS = {
    "primary": "#282561",      # Brand navy
    "secondary": "#00B48D",    # Teal accent
    "accent": "#8DC63F",       # Light green highlight
    "success": "#007F54",      # Dark green
    "warning": "#FFC107",      # Yellow
    "background": "#FFFFFF",   # White
    "light_bg": "#F8F9FA",     # Light gray background
    "text": "#282561",         # Navy text
    "text_muted": "#6C757D",   # Muted gray text
    "border": "#E9ECEF"        # Light border
}


def apply_easyfairs_styling():
    """Apply enhanced Easyfairs brand styling to Streamlit app."""
    
    st.markdown(f"""
    <style>
    /* Import modern fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Global styling */
    * {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}
    
    /* Main container */
    .main .block-container {{
        padding-top: 1rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }}
    
    body {{
        background-color: {EASYFAIRS_COLORS['light_bg']};
        color: {EASYFAIRS_COLORS['text']};
    }}
    
    /* Enhanced header with modern gradient */
    .main-header {{
        background: linear-gradient(135deg, {EASYFAIRS_COLORS['primary']} 0%, #1a1847 50%, {EASYFAIRS_COLORS['secondary']} 100%);
        color: white;
        padding: 2.5rem 2.5rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(40, 37, 97, 0.15);
        position: relative;
        overflow: hidden;
    }}
    
    .main-header::before {{
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, rgba(141, 198, 63, 0.15) 0%, transparent 70%);
        border-radius: 50%;
    }}
    
    .main-header::after {{
        content: '';
        position: absolute;
        bottom: -30%;
        left: -5%;
        width: 250px;
        height: 250px;
        background: radial-gradient(circle, rgba(0, 180, 141, 0.1) 0%, transparent 70%);
        border-radius: 50%;
    }}
    
    .header-content {{
        position: relative;
        z-index: 1;
        display: flex;
        align-items: center;
        gap: 2rem;
    }}
    
    .header-logo {{
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        padding: 0.75rem 1rem;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }}
    
    .header-logo img {{
        max-height: 45px;
        width: auto;
        display: block;
        filter: brightness(0) invert(1);
    }}
    
    .header-text {{
        flex: 1;
    }}
    
    .header-text h1 {{
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: {EASYFAIRS_COLORS['accent']};
    }}
    
    .header-text .subtitle {{
        margin: 0.5rem 0 0.3rem 0;
        font-size: 1rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.15em;
        opacity: 0.95;
        color: white;
    }}
    
    .header-text .tagline {{
        margin: 0.5rem 0 0 0;
        font-size: 1.05rem;
        opacity: 0.9;
        line-height: 1.6;
        max-width: 600px;
    }}
    
    /* Chat section title */
    .chat-section-title {{
        font-size: 1.5rem;
        font-weight: 700;
        color: {EASYFAIRS_COLORS['primary']};
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.75rem;
        border-bottom: 3px solid {EASYFAIRS_COLORS['secondary']};
    }}
    
    /* Enhanced chat container */
    .chat-container {{
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 2px 20px rgba(0, 0, 0, 0.06);
        margin-bottom: 2rem;
        border: 1px solid {EASYFAIRS_COLORS['border']};
    }}
    
    /* Chat message styling with better contrast */
    .stChatMessage {{
        padding: 1.25rem !important;
        margin-bottom: 1rem !important;
        border-radius: 12px !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05) !important;
    }}
    
    .stChatMessage[data-testid="chat-message-user"] {{
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%) !important;
        border-left: 4px solid {EASYFAIRS_COLORS['secondary']} !important;
    }}
    
    .stChatMessage[data-testid="chat-message-assistant"] {{
        background: linear-gradient(135deg, #f0fdf9 0%, #ffffff 100%) !important;
        border-left: 4px solid {EASYFAIRS_COLORS['accent']} !important;
    }}
    
    /* Enhanced input styling */
    .stChatInput {{
        border-top: 2px solid {EASYFAIRS_COLORS['border']} !important;
        padding-top: 1rem !important;
        margin-top: 1rem !important;
    }}
    
    .stChatInput > div {{
        border-radius: 12px !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08) !important;
    }}
    
    .stChatInput textarea {{
        border-color: {EASYFAIRS_COLORS['secondary']} !important;
        font-size: 1rem !important;
    }}
    
    .stChatInput textarea:focus {{
        border-color: {EASYFAIRS_COLORS['primary']} !important;
        box-shadow: 0 0 0 2px rgba(40, 37, 97, 0.1) !important;
    }}
    
    /* Enhanced button styling */
    .stButton > button {{
        background: linear-gradient(135deg, {EASYFAIRS_COLORS['primary']} 0%, {EASYFAIRS_COLORS['secondary']} 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 0.95rem;
        letter-spacing: 0.02em;
        box-shadow: 0 4px 12px rgba(40, 37, 97, 0.2);
        transition: all 0.3s ease;
        text-transform: none;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(40, 37, 97, 0.3);
    }}
    
    .stButton > button:active {{
        transform: translateY(0);
    }}
    
    /* Sample query buttons */
    .sample-query-btn button {{
        background: white !important;
        color: {EASYFAIRS_COLORS['primary']} !important;
        border: 2px solid {EASYFAIRS_COLORS['border']} !important;
        border-radius: 10px !important;
        padding: 0.8rem 1.2rem !important;
        font-weight: 500 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
        transition: all 0.3s ease !important;
    }}
    
    .sample-query-btn button:hover {{
        border-color: {EASYFAIRS_COLORS['secondary']} !important;
        background: {EASYFAIRS_COLORS['light_bg']} !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1) !important;
    }}
    
    /* Enhanced sidebar */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {EASYFAIRS_COLORS['light_bg']} 0%, white 100%) !important;
        border-right: 1px solid {EASYFAIRS_COLORS['border']} !important;
    }}
    
    section[data-testid="stSidebar"] > div {{
        padding-top: 2rem;
    }}
    
    .sidebar-section {{
        background: white;
        padding: 1.25rem;
        border-radius: 12px;
        margin-bottom: 1.25rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        border: 1px solid {EASYFAIRS_COLORS['border']};
    }}
    
    .sidebar-title {{
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: {EASYFAIRS_COLORS['primary']};
        margin-bottom: 0.75rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid {EASYFAIRS_COLORS['secondary']};
    }}
    
    .sidebar-list {{
        list-style: none;
        padding: 0;
        margin: 0;
    }}
    
    .sidebar-list li {{
        padding: 0.5rem 0;
        color: {EASYFAIRS_COLORS['text']};
        font-size: 0.9rem;
        border-bottom: 1px solid {EASYFAIRS_COLORS['border']};
    }}
    
    .sidebar-list li:last-child {{
        border-bottom: none;
    }}
    
    .sidebar-list li::before {{
        content: "→";
        color: {EASYFAIRS_COLORS['secondary']};
        font-weight: bold;
        margin-right: 0.5rem;
    }}
    
    /* Stats card */
    .stats-card {{
        background: linear-gradient(135deg, {EASYFAIRS_COLORS['primary']} 0%, {EASYFAIRS_COLORS['secondary']} 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 0.75rem;
        text-align: center;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
    }}
    
    .stats-number {{
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }}
    
    .stats-label {{
        font-size: 0.85rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    
    /* Enhanced expander */
    .streamlit-expanderHeader {{
        background: {EASYFAIRS_COLORS['light_bg']} !important;
        border-radius: 8px !important;
        border: 1px solid {EASYFAIRS_COLORS['border']} !important;
        font-weight: 600 !important;
        color: {EASYFAIRS_COLORS['primary']} !important;
    }}
    
    .streamlit-expanderContent {{
        color: {EASYFAIRS_COLORS['primary']} !important;
    }}
    
    .streamlit-expanderContent p, 
    .streamlit-expanderContent div {{
        color: {EASYFAIRS_COLORS['primary']} !important;
    }}
    
    /* Footer styling */
    .footer {{
        background: linear-gradient(135deg, {EASYFAIRS_COLORS['primary']} 0%, {EASYFAIRS_COLORS['secondary']} 100%);
        color: white;
        padding: 2rem;
        margin-top: 3rem;
        border-radius: 16px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }}
    
    .footer-title {{
        font-size: 1.2rem;
        font-weight: 700;
        margin-bottom: 0.75rem;
    }}
    
    .footer-links {{
        margin: 1rem 0;
    }}
    
    .footer-links a {{
        color: white !important;
        text-decoration: none;
        padding: 0 1rem;
        border-right: 1px solid rgba(255, 255, 255, 0.3);
        transition: opacity 0.3s ease;
    }}
    
    .footer-links a:last-child {{
        border-right: none;
    }}
    
    .footer-links a:hover {{
        opacity: 0.8;
    }}
    
    .footer-disclaimer {{
        font-size: 0.85rem;
        opacity: 0.9;
        margin-top: 1rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.2);
    }}
    
    /* Sample queries section */
    .sample-queries-section {{
        background: white;
        padding: 2rem;
        border-radius: 16px;
        margin: 2rem 0;
        box-shadow: 0 2px 20px rgba(0, 0, 0, 0.06);
        border: 1px solid {EASYFAIRS_COLORS['border']};
    }}
    
    .sample-queries-title {{
        font-size: 1.3rem;
        font-weight: 700;
        color: {EASYFAIRS_COLORS['primary']};
        margin-bottom: 1.25rem;
        text-align: center;
    }}
    
    /* Spinner customization */
    .stSpinner > div {{
        border-top-color: {EASYFAIRS_COLORS['secondary']} !important;
    }}
    
    /* Success/Info/Warning boxes */
    .stSuccess {{
        background-color: #d4edda !important;
        border-left: 4px solid {EASYFAIRS_COLORS['success']} !important;
        border-radius: 8px !important;
    }}
    
    .stInfo {{
        background-color: #d1ecf1 !important;
        border-left: 4px solid {EASYFAIRS_COLORS['primary']} !important;
        border-radius: 8px !important;
    }}
    
    .stWarning {{
        background-color: #fff3cd !important;
        border-left: 4px solid {EASYFAIRS_COLORS['warning']} !important;
        border-radius: 8px !important;
    }}
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: {EASYFAIRS_COLORS['light_bg']};
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: {EASYFAIRS_COLORS['secondary']};
        border-radius: 4px;
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: {EASYFAIRS_COLORS['primary']};
    }}
    </style>
    """, unsafe_allow_html=True)


def create_header():
    """Create the main header with enhanced Easyfairs branding."""
    st.markdown("""
    <div class='main-header'>
        <div class='header-content'>
            <div class='header-logo'>
                <img src='data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIwIiBoZWlnaHQ9IjQwIiB2aWV3Qm94PSIwIDAgMTIwIDQwIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciPjx0ZXh0IHg9IjEwIiB5PSIyNSIgZm9udC1mYW1pbHk9IkFyaWFsLCBzYW5zLXNlcmlmIiBmb250LXNpemU9IjI0IiBmb250LXdlaWdodD0iYm9sZCIgZmlsbD0id2hpdGUiPkVhc3lmYWlyczwvdGV4dD48L3N2Zz4=' alt='Easyfairs'>
            </div>
            <div class='header-text'>
                <h1>Public EasyGPT</h1>
                <div class='tagline'>Let's help you get started</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def create_sidebar():
    """Create enhanced sidebar with information and navigation."""
    
    with st.sidebar:
        # Navigation sections
        st.markdown("""
        <div class='sidebar-section'>
            <div class='sidebar-title'>Sample Questions</div>
            <ul class='sidebar-list'>
                <li>How can you help my Healthcare org</li>
                <li>Events coming up in France</li>
                <li>Healthcare events next quarter</li>
                <li>How can I be an exhibitor</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


        st.markdown("""
        <div class='sidebar-section'>
            <div class='sidebar-title'>About Us</div>
            <ul class='sidebar-list'>
                <li>Who we are</li>
                <li>How we work</li>
                <li>What drives us</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class='sidebar-section'>
            <div class='sidebar-title'>Our Events</div>
            <ul class='sidebar-list'>
                <li>Event calendar</li>
                <li>Why exhibit</li>
                <li>Stand packages</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class='sidebar-section'>
            <div class='sidebar-title'>Sustainability</div>
            <ul class='sidebar-list'>
                <li>Act for the planet</li>
                <li>Act for society</li>
                <li>Act for our people</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class='sidebar-section'>
            <div class='sidebar-title'>Career</div>
            <ul class='sidebar-list'>
                <li>Caring culture</li>
                <li>Learning & development</li>
                <li>Career pathways</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Event coverage stats
        st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
        st.markdown("<div class='sidebar-title'>🌍 Event Coverage</div>", unsafe_allow_html=True)
        
        try:
            from app.core.retrieval import get_all_countries, get_all_sectors
            countries = get_all_countries()
            sectors = get_all_sectors()
            
            st.markdown(f"""
            <div class='stats-card'>
                <div class='stats-number'>{len(countries)}</div>
                <div class='stats-label'>Countries</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class='stats-card'>
                <div class='stats-number'>{len(sectors)}</div>
                <div class='stats-label'>Industry Sectors</div>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("📍 View Countries"):
                st.markdown(f"<div style='color: {EASYFAIRS_COLORS['primary']};'>", unsafe_allow_html=True)
                for country in countries:
                    st.markdown(f"<p style='color: {EASYFAIRS_COLORS['primary']};'>• {country}</p>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
            
            with st.expander("🏭 View Sectors"):
                st.markdown(f"<div style='color: {EASYFAIRS_COLORS['primary']};'>", unsafe_allow_html=True)
                for sector in sectors[:8]:
                    st.markdown(f"<p style='color: {EASYFAIRS_COLORS['primary']};'>• {sector}</p>", unsafe_allow_html=True)
                if len(sectors) > 8:
                    st.markdown(f"<p style='color: {EASYFAIRS_COLORS['primary']};'>... and {len(sectors) - 8} more</p>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
                    
        except Exception as e:
            st.write("📊 Event data loading...")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Important notice
        st.markdown(f"""
        <div class='sidebar-section' style='background: linear-gradient(135deg, #fff3cd 0%, #ffffff 100%); border-left: 4px solid #FFC107;'>
            <div class='sidebar-title'>⚠️ Important Notice</div>
            <p style='font-size: 0.85rem; line-height: 1.6; margin: 0; color: {EASYFAIRS_COLORS['primary']};'>
                This is a <strong>proof of concept</strong> and not legally or commercially binding.
            </p>
            <p style='font-size: 0.85rem; line-height: 1.6; margin-top: 0.75rem; color: {EASYFAIRS_COLORS['primary']};'>
                For official information, visit 
                <a href='https://www.easyfairs.com' target='_blank' style='color: {EASYFAIRS_COLORS['primary']}; font-weight: 600;'>easyfairs.com</a>
            </p>
        </div>
        """, unsafe_allow_html=True)


def create_footer():
    """Create enhanced footer with disclaimer and branding."""
    
    st.markdown(f"""
    <div class="footer">
        <div class="footer-title">Public EasyGPT</div>
        <div class="footer-links">
            <a href="https://www.easyfairs.com" target="_blank">Visit Easyfairs.com</a>
            <a href="https://www.easyfairs.com/about-us/" target="_blank">About Us</a>
            <a href="https://www.easyfairs.com/events/" target="_blank">Our Events</a>
            <a href="https://www.easyfairs.com/contact/" target="_blank">Contact</a>
        </div>
        <div class="footer-disclaimer">
            This is a POC demonstration by Chigozilai Kejeh. All information should be verified through official channels.<br>
        </div>
    </div>
    """, unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables."""
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": """👋 **Hello! Welcome to EasyGPT**

I'm your intelligent assistant for all things Easyfairs. I can help you with:

**📋 General Information**
• Learn about Easyfairs company, mission, and values
• Understand our services and how we work

**🎪 Event & Exhibition Details**
• Discover upcoming events near you
• Get specific information about any Easyfairs event
• Learn about exhibiting benefits and packages

**💼 Exhibitor Support**
• Tips for successful exhibition preparation
• Information about stand options and packages
• Best practices for maximizing your event presence

**What would you like to know today?**"""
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
    """Handle new user input and generate streaming response."""
    
    if prompt := st.chat_input("💬 Type your question here..."):
        st.session_state.query_count += 1
        
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            try:
                from app.core.streaming import handle_user_query_stream
                
                # Stream response with placeholder
                placeholder = st.empty()
                full_response = ""
                
                for chunk in handle_user_query_stream(prompt):
                    full_response += chunk
                    placeholder.markdown(full_response + "▌")
                
                # Final render without cursor
                placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
                    
            except Exception as e:
                error_message = ("I apologize, but I'm experiencing technical difficulties. "
                               "Please try again or visit the official Easyfairs website for assistance.")
                st.error(f"Error: {str(e)}")
                st.markdown(error_message)
                st.session_state.messages.append({"role": "assistant", "content": error_message})


def create_sample_queries():
    """Create enhanced quick-access sample queries."""
    
    st.markdown("""
    <div class='sample-queries-section'>
        <div class='sample-queries-title'>💭 Try These Sample Questions</div>
    """, unsafe_allow_html=True)
    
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
            # Use custom CSS class for sample query buttons
            st.markdown('<div class="sample-query-btn">', unsafe_allow_html=True)
            if st.button(f"💡 {query}", key=f"sample_{i}", use_container_width=True):
                # Add user message
                st.session_state.messages.append({"role": "user", "content": query})
                
                # Display user message immediately
                with st.chat_message("user"):
                    st.markdown(query)
                
                # Stream assistant response in quick mode for sample queries
                with st.chat_message("assistant"):
                    try:
                        from app.core.streaming import handle_user_query_stream
                        placeholder = st.empty()
                        full_response = ""
                        
                        # Use quick_mode=True for faster, more concise responses
                        for chunk in handle_user_query_stream(query, quick_mode=True):
                            full_response += chunk
                            placeholder.markdown(full_response + "▌")
                        
                        placeholder.markdown(full_response)
                        st.session_state.messages.append({"role": "assistant", "content": full_response})
                        
                    except Exception as e:
                        error_msg = "I apologize, but I'm having trouble processing that request."
                        st.markdown(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
                
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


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
            'About': "EasyGPT - Your intelligent Easyfairs assistant powered by AI"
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
    st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
    
    # Display chat history
    display_chat_history()
    
    # Handle new input
    handle_user_input()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Show sample queries if minimal conversation
    if len(st.session_state.messages) <= 1:
        create_sample_queries()
    
    # Footer
    create_footer()
    
    # Debug info (collapsible)
    with st.expander("🔧 Debug Information", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Query Count", st.session_state.query_count)
        with col2:
            st.metric("Messages", len(st.session_state.messages))
        with col3:
            st.metric("Status", "✅ Active")
        
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = [st.session_state.messages[0]]
            st.session_state.query_count = 0
            st.rerun()


if __name__ == "__main__":
    main()