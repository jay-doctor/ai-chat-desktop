# Project Details - AI Chat Desktop

## Architecture

### Backend (Python)
**Streaming Implementation**:
- Requests library for Gemini API calls
- Server-Sent Events (SSE) parsing for token streaming
- Callback-based token delivery to UI
- Session tracking with UUID identifiers

### Frontend (PyQt5)
**Main Window** (`main_window.py` - 180 lines)
- Chat UI with real-time token display
- User message input with Ctrl+Enter send
- Threading for non-blocking streaming

**Dashboard** (`analytics_dashboard.py` - 74 lines)
- Message history table
- Sentiment distribution stats
- Color-coded by sentiment

**Sentiment** (`sentiment_analyzer.py` - 14 lines)
- TextBlob wrapper for polarity analysis
- Thresholds: >0.1 Positive, <-0.1 Negative, else Neutral

## Data Flow

```
User Input
    ↓
MainWindow.on_send()
    ↓
Backend (C++ or Python)
    ↓
Stream tokens via callback
    ↓
Display in real-time
    ↓
Sentiment Analysis (parallel thread)
    ↓
Update Dashboard
```

## Dependencies

**Python**:
- PyQt5 (5.15.9) - GUI framework
- requests (2.31.0) - HTTP library  
- textblob (0.17.1) - Sentiment analysis
- python-dotenv (1.0.0) - .env support
- google-generativeai (optional, for direct Gemini SDK)

## File Sizes

| File | Lines | Purpose |
|------|-------|---------|
| main.py | 16 | App launcher |
| main_window.py | 180 | UI + logic |
| analytics_dashboard.py | 74 | Stats display |
| sentiment_analyzer.py | 14 | Sentiment wrapper |
| chat_backend_python.py | 186 | Streaming backend |
| chat_backend.cpp | ~150 | Streaming (C++) |

## Build & Run

**C++ backend** (optional, for performance):
```bash
cd backend && mkdir build && cd build
cmake .. && cmake --build .
```

**Run app** (auto-detects backend):
```bash
python frontend/main.py
```

## Notes
- In-memory chat only (MVP)
- Single-user, single-window app
- English text support
- Error retry via UI button
