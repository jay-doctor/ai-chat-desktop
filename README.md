# AI Chat Desktop

Streaming AI chat application with real-time token display and sentiment analysis.

## Quick Start

```bash
# Configure API key
cp .env.example .env
# Add your OPENAI_API_KEY to .env

# Install & run
pip install -r requirements.txt
python frontend/main.py
```

## Features

- **Real-time Streaming**: Tokens appear as they arrive
- **Sentiment Analysis**: Auto-detect positive/negative/neutral sentiment
- **Analytics Dashboard**: View chat history and sentiment statistics
- **Python Backend**: Reliable, cross-platform streaming implementation

## Usage

- **Send message**: Type + Ctrl+Enter
- **View analytics**: Click Dashboard button
- **Retry on error**: Click Retry button

## Architecture

See [PROJECT.md](PROJECT.md) for technical details:
- Python streaming backend
- Data flow diagram
- Dependencies and installation
