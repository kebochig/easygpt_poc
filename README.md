# EasyGPT POC - Easyfairs Public Assistant

This is a Proof of Concept (POC) implementation of EasyGPT, a public-facing AI assistant for Easyfairs that can answer questions about the company, exhibiting, and upcoming events.

## Overview

EasyGPT handles three main types of queries:
1. **General Easyfairs FAQs** - Corporate information, sustainability, careers
2. **Exhibitor FAQs** - Information about exhibiting, stand packages, benefits  
3. **Events Near Me** - Location-based event discovery and event-specific questions

## Tech Stack

- **Python 3.8+**
- **ChromaDB** - Vector database for semantic search
- **LangChain** - LLM orchestration framework
- **OpenAI** - Embeddings and text generation
- **Streamlit** - Web interface (Phase 3)
- **BeautifulSoup4** - Web scraping
- **Requests** - HTTP client

## Project Structure

```
easygpt_poc/
├── app/
│   ├── core/
│   │   ├── config.py          # Configuration settings
│   │   ├── llm.py             # LLM wrapper using LangChain
│   │   ├── retrieval.py       # Vector store retrieval (Phase 2)
│   │   ├── intent.py          # Intent detection (Phase 2)
│   │   └── pipelines.py       # RAG pipelines (Phase 2)
│   └── ui/
│       └── streamlit_app.py   # Streamlit interface (Phase 3)
├── ingestion/
│   ├── utils.py               # Web scraping utilities
│   ├── scrape_general.py      # Corporate content scraping
│   ├── scrape_exhibitor.py    # Exhibitor knowledge ingestion
│   └── scrape_events.py       # Event content scraping
├── data/
│   ├── exhibitor_kb.json      # Curated exhibitor knowledge
│   ├── events_catalogue.json  # Structured events data
│   ├── raw_html/             # Scraped HTML content
│   └── processed/            # Processed content
├── chroma/                   # ChromaDB vector store
├── requirements.txt          # Python dependencies
├── test_ingestion.py        # Test suite for ingestion
└── README.md               # This file
```

## Installation and Setup

### 1. Install Dependencies

```bash
cd easygpt_poc
pip install -r requirements.txt
```

### 2. Set Environment Variables

Create a `.env` file or set environment variables:

```bash
export OPENAI_API_KEY="your-openai-api-key-here"
```

### 3. Test the Installation

Run the test suite to verify everything is working:

```bash
python test_ingestion.py
```

## Phase 1: Data Ingestion (Current)

### Components Implemented

- ✅ **Project Structure**: Complete directory layout
- ✅ **Configuration**: Settings and environment handling
- ✅ **LLM Wrapper**: OpenAI integration via LangChain
- ✅ **Web Scraping**: HTML extraction and text processing
- ✅ **Data Sources**: 
  - Curated exhibitor knowledge base (12 items)
  - Events catalogue (10 sample events)
  - Corporate pages scraping capability
- ✅ **Vector Store**: ChromaDB integration
- ✅ **Test Suite**: Comprehensive testing framework

### Run Data Ingestion

1. **Exhibitor Knowledge** (fastest, uses curated JSON):
   ```bash
   python ingestion/scrape_exhibitor.py
   ```

2. **Corporate Content** (scrapes Easyfairs websites):
   ```bash
   python ingestion/scrape_general.py
   ```

3. **Event Content** (scrapes event pages with fallback to sample data):
   ```bash
   python ingestion/scrape_events.py
   ```

### Vector Collections Created

- `kb_general` - Corporate/general Easyfairs knowledge
- `kb_exhibitor` - Exhibitor-specific content 
- `kb_events` - Event-level content tagged with event IDs

## Phase 2: Retrieval and Pipelines (Next)

Components to implement:
- [ ] `app/core/retrieval.py` - Vector store retrieval functions
- [ ] `app/core/intent.py` - Rule-based intent detection
- [ ] `app/core/pipelines.py` - RAG pipelines with system prompts
- [ ] Event catalogue search functionality

## Phase 3: UI and Integration (Future)

Components to implement:
- [ ] `app/ui/streamlit_app.py` - Chat interface
- [ ] End-to-end integration testing
- [ ] Deployment configuration

## Phase 4: Evaluation (Future)

Components to implement:
- [ ] Test question dataset (30-50 questions)
- [ ] Evaluation metrics and scripts
- [ ] Performance tuning and optimization

## Configuration

Key settings in `app/core/config.py`:
- `EMBEDDING_MODEL`: OpenAI embedding model
- `LLM_MODEL`: GPT model for text generation  
- `DEFAULT_CHUNK_SIZE`: Text chunking size (800 chars)
- `EVENTS_NEAR_ME_MONTHS`: Time window for events (3 months)

## Data Sources

### Exhibitor Knowledge
- 12 curated articles covering exhibiting benefits, stand packages, lead generation, ROI measurement
- Topics: overview, packages, marketing, preparation, design, networking, sustainability

### Events Catalogue
- 10 sample events across Europe
- Sectors: Packaging, Logistics, Security, Cleaning, Food Tech, Automation, Healthcare, Energy, Maritime, Construction
- Date range: December 2025 - February 2026

### Corporate Content
- Easyfairs main website sections
- About us, sustainability, careers, markets
- Automatically categorized and chunked

## Testing

Run tests individually:

```bash
# Test environment setup
python -c "from test_ingestion import test_environment; test_environment()"

# Test LLM configuration  
python -c "from test_ingestion import test_llm_config; test_llm_config()"

# Test ingestion utilities
python -c "from test_ingestion import test_ingestion_utils; test_ingestion_utils()"
```

## Safety and Guidelines

- System prompts prevent sharing pricing/contractual information
- Professional British English tone
- Source attribution for all answers
- Graceful degradation when information unavailable
- Clear disclaimers about POC nature

## Next Steps

1. Complete Phase 1 testing and validation
2. Implement Phase 2: Retrieval and RAG pipelines
3. Build Phase 3: Streamlit chat interface
4. Create evaluation framework (Phase 4)

## Troubleshooting

### Common Issues

1. **ChromaDB Import Error**: Ensure `chromadb` is properly installed
2. **OpenAI API Error**: Verify `OPENAI_API_KEY` is set and valid
3. **Web Scraping Fails**: Check internet connection and URL accessibility
4. **Memory Issues**: Reduce chunk sizes or batch processing

### Debug Mode

Set environment variable for verbose logging:
```bash
export DEBUG=1
```

## License

This is a POC implementation for Easyfairs. Not for production use.