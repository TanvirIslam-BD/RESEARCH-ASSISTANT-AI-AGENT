# Research Assistant Web UI - User Guide

A beautiful, modern web interface for the Research Assistant AI Agent with PDF upload and intelligent Q&A capabilities.

## 🎨 Features

### User Interface
- **Modern Gradient Design**: Purple gradient background with glassmorphism cards
- **Responsive Layout**: Works on desktop, tablet, and mobile devices
- **Real-time Updates**: Live statistics and progress tracking
- **Smooth Animations**: Fade-in messages, typing indicators, smooth transitions
- **Professional Typography**: Inter font family for clean readability

### Functionality
- ✅ **Drag & Drop PDF Upload**: Intuitive file upload with visual feedback
- ✅ **Real-time Progress Bars**: See upload progress as PDFs are processed
- ✅ **Chat Interface**: Clean, WhatsApp-style conversation UI
- ✅ **Document Management**: View, summarize, and delete uploaded PDFs
- ✅ **Memory Visualization**: Track short-term and long-term memory usage
- ✅ **Source Citations**: See which document chunks answered your questions
- ✅ **Session Persistence**: Maintains context across page refreshes

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

### 3. Access the Web UI

Open your browser and navigate to:
```
http://localhost:5000
```

## 📖 How to Use

### Upload PDFs

**Method 1: Drag & Drop**
1. Drag a PDF file from your computer
2. Drop it onto the upload area (highlighted in purple)
3. Watch the progress bar as it processes

**Method 2: Browse**
1. Click "Browse Files" button
2. Select one or more PDF files
3. Upload automatically starts

**Upload Feedback:**
- ✅ Green success notification when complete
- ❌ Red error notification if something fails
- Progress bar shows processing status
- Document appears in "My Documents" list

### Ask Questions

**Simple Query:**
1. Type your question in the chat input box
2. Press Enter or click the send button 📤
3. Watch the typing indicator (three animated dots)
4. Receive AI-generated answer with source citations

**Follow-up Questions:**
- The agent remembers conversation context
- Ask "Can you explain that further?" without repeating context
- Short-term memory tracks last 20 messages

**Example Questions:**
```
- "What is the main finding of this paper?"
- "Summarize the methodology section"
- "What are the key conclusions?"
- "Compare this with the previous document"
- "What does the author say about [topic]?"
```

### View Document Summaries

1. Find the document in "My Documents" list
2. Click the eye icon 👁️
3. AI generates and displays a comprehensive summary
4. Summary is cached for future quick access

### Delete Documents

1. Find the document in "My Documents" list
2. Click the trash icon 🗑️
3. Confirm deletion in the popup
4. Document is removed from the list (but long-term memory persists)

### Monitor Memory

**Header Statistics:**
- **Documents**: Total PDFs uploaded
- **Queries**: Number of questions asked
- **Memory Items**: Total long-term memory entries

**Memory Status Card:**
- **Session ID**: Your unique session identifier
- **Short-term**: Conversation messages (max 20)
- **Long-term**: Persistent storage items

## 🎯 API Endpoints

The web UI communicates with these backend endpoints:

### POST `/api/upload`
Upload and process a PDF file

**Form Data:**
```
file: PDF file (max 50MB)
session_id: string
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully processed...",
  "document": {
    "document_id": "...",
    "name": "...",
    "chunks_count": 42
  }
}
```

### POST `/api/query`
Ask a question about documents

**JSON Body:**
```json
{
  "session_id": "session_123",
  "question": "What is the main topic?",
  "document_id": "optional_specific_doc"
}
```

**Response:**
```json
{
  "success": true,
  "answer": "The main topic is...",
  "sources": [
    {
      "document_name": "Research Paper",
      "chunk_index": 5,
      "text_preview": "..."
    }
  ]
}
```

### POST `/api/summary`
Generate document summary

**JSON Body:**
```json
{
  "session_id": "session_123",
  "document_id": "doc_456"
}
```

**Response:**
```json
{
  "success": true,
  "summary": "This document discusses..."
}
```

### POST `/api/cross-reference`
Query across multiple documents

**JSON Body:**
```json
{
  "session_id": "session_123",
  "question": "Compare approaches...",
  "document_ids": ["doc1", "doc2"]
}
```

**Response:**
```json
{
  "success": true,
  "answer": "Comparing the documents...",
  "sources": [...],
  "documents_referenced": ["doc1", "doc2"]
}
```

### POST `/api/compare`
Compare multiple documents

**JSON Body:**
```json
{
  "session_id": "session_123",
  "document_ids": ["doc1", "doc2"],
  "aspect": "methodology"
}
```

### POST `/api/stats`
Get memory statistics

**JSON Body:**
```json
{
  "session_id": "session_123"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "session_id": "session_123",
    "short_term_messages": 8,
    "long_term_items": 156,
    "documents_stored": 2
  }
}
```

### POST `/api/documents`
List all documents for session

### POST `/api/clear-session`
Clear short-term memory

## 🎨 UI Components

### Color Scheme
```css
Primary Color: #4f46e5 (Indigo)
Secondary Color: #06b6d4 (Cyan)
Success Color: #10b981 (Green)
Danger Color: #ef4444 (Red)
Background Gradient: #667eea → #764ba2 (Purple)
```

### Layout Structure

```
┌─────────────────────────────────────────────────┐
│                    Header                        │
│  Title | Stats (Docs, Queries, Memory)          │
└─────────────────────────────────────────────────┘
┌──────────────┬──────────────────────────────────┐
│  Sidebar     │       Chat Area                  │
│              │                                   │
│  ┌────────┐  │  ┌─────────────────────────────┐ │
│  │Upload  │  │  │                             │ │
│  │Area    │  │  │    Chat Messages            │ │
│  └────────┘  │  │    (Scrollable)             │ │
│              │  │                             │ │
│  ┌────────┐  │  └─────────────────────────────┘ │
│  │My Docs │  │  ┌─────────────────────────────┐ │
│  │  📄 Doc1│  │  │  Input Box  |  Send Button │ │
│  │  📄 Doc2│  │  └─────────────────────────────┘ │
│  └────────┘  │                                   │
│              │                                   │
│  ┌────────┐  │                                   │
│  │Memory  │  │                                   │
│  │Stats   │  │                                   │
│  └────────┘  │                                   │
└──────────────┴──────────────────────────────────┘
```

### Message Types

**User Messages:**
- Blue gradient background
- Right-aligned avatar (👤)
- White text

**AI Messages:**
- Light gray background
- Left-aligned avatar (🤖)
- Dark text
- Source citations (if available)

**Typing Indicator:**
- Three animated dots
- Appears while AI is thinking

### Animations

**Fade In:**
- New messages slide in from bottom
- Smooth 0.3s transition

**Typing Dots:**
- Bounce animation with 0.2s delay between dots
- 1.4s total cycle

**Progress Bar:**
- Gradient fill (indigo → cyan)
- Smooth width transition

## 🔧 Customization

### Change Colors

Edit `static/css/style.css`:

```css
:root {
    --primary-color: #your-color;
    --secondary-color: #your-color;
    /* etc. */
}
```

### Adjust Memory Limits

Edit `config.py`:

```python
MAX_SHORT_TERM_MESSAGES = 20  # Change limit
LONG_TERM_RETRIEVAL_COUNT = 5  # Results per query
```

### Change File Size Limit

Edit `app.py`:

```python
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
```

## 📱 Responsive Design

**Desktop (>1024px):**
- Two-column layout (sidebar | chat)
- Full features visible

**Tablet (768px - 1024px):**
- Single column layout
- Chat area on top
- Sidebar below

**Mobile (<768px):**
- Compact padding
- Smaller fonts
- Touch-optimized buttons
- Scrollable document list

## 🐛 Troubleshooting

### Upload Fails
**Problem:** PDF upload returns error
**Solutions:**
- Check file size (<50MB)
- Verify it's a valid PDF
- Check console for error messages
- Ensure `uploads/` folder has write permissions

### No Response to Questions
**Problem:** Questions don't get answers
**Solutions:**
- Ensure at least one PDF is uploaded
- Check session_id is consistent
- Verify Groq API key in `config.py`
- Check browser console for errors

### Memory Stats Not Updating
**Problem:** Statistics don't change
**Solutions:**
- Refresh the page
- Check `/api/stats` endpoint in network tab
- Verify session_id is being sent

### Styling Issues
**Problem:** UI looks broken
**Solutions:**
- Hard refresh (Ctrl+Shift+R)
- Clear browser cache
- Check `static/css/style.css` loaded
- Verify Flask static file serving

## 🚀 Performance Tips

1. **Upload smaller PDFs first** to test the system
2. **Use specific questions** for faster, more accurate answers
3. **Leverage short-term memory** with follow-up questions
4. **Generate summaries** for quick document overviews
5. **Clear session** when starting fresh topics

## 🔒 Security Notes

**Important:**
- Currently uses hardcoded API keys (development only)
- No user authentication (single-user mode)
- Sessions stored in memory (lost on server restart)
- Uploaded files saved to `uploads/` folder

**For Production:**
- Add user authentication
- Use environment variables for API keys
- Implement session database
- Add file cleanup routines
- Enable HTTPS
- Add rate limiting

## 📈 Future Enhancements

Potential additions:
- [ ] User authentication and multi-user support
- [ ] Persistent session storage (Redis/database)
- [ ] Streaming responses (Server-Sent Events)
- [ ] File upload queue for multiple PDFs
- [ ] Export conversation history
- [ ] Dark/light theme toggle
- [ ] Voice input for questions
- [ ] Document comparison UI
- [ ] Advanced search filters
- [ ] Collaborative sessions

## 📄 License

This web UI is part of the Research Assistant AI project and follows the same license terms.

## 🤝 Contributing

To improve the web UI:
1. Edit `templates/index.html` for structure
2. Edit `static/css/style.css` for styling
3. Edit `static/js/app.js` for functionality
4. Edit `app.py` for backend API

Test thoroughly before deploying!
