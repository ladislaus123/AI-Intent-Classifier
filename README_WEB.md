# Boat Query System - Web Interface

A WhatsApp-inspired web interface for the Boat Query System with voice input support.

## Features

- 🎨 **WhatsApp-Inspired Design**: Clean, modern chat interface
- 💬 **Text Input**: Type your queries directly
- 🎤 **Voice Input**: Record voice messages that are automatically transcribed using Whisper
- 🤖 **AI-Powered**: Uses Phi3 Mini for intent recognition
- 🔍 **Fuzzy Matching**: Finds boats even with spelling errors
- 📊 **Real-time Results**: Get instant responses about boat status, codes, and more

## Prerequisites

Make sure you have the following installed:

1. **Python 3.8+**
2. **Ollama** with Phi3 model
3. **Required Python packages**:
   ```bash
   pip install flask requests rapidfuzz sounddevice scipy openai-whisper
   ```

## Project Structure

```
phi3/
├── app.py                      # Flask web server
├── main.py                     # Main query system logic
├── intelligent.py              # Phi3 intent decoder
├── retrieve_assets.py          # Assets API module
├── retrieve_operation.py       # Operation API module
├── retrieve_last_position.py   # Last position API module
├── voice.py                    # Voice recording & transcription
├── templates/
│   └── index.html             # Main HTML template
├── static/
│   ├── style.css              # WhatsApp-inspired styles
│   └── script.js              # Frontend JavaScript
└── uploads/                    # Temporary voice recordings
```

## How to Run

1. **Start Ollama** (in a separate terminal):
   ```bash
   ollama serve
   ```

2. **Ensure Phi3 model is available**:
   ```bash
   ollama pull phi3:mini
   ```

3. **Start the web server**:
   ```bash
   python app.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Using the Interface

### Text Queries

1. Type your question in the message box
2. Click the send button (➤) or press Enter
3. Wait for the AI to process and respond

**Example queries:**
- "What's the code for boat CBO Arpoador?"
- "Get status of boat Alpha"
- "Show me the operational status for boat 123"
- "What's the description for boat Beta?"

### Voice Queries

1. Click the microphone button (🎤)
2. Speak your query
3. Click the microphone button again to stop recording
4. The system will:
   - Transcribe your voice to text using Whisper
   - Display the transcribed text
   - Process the query automatically
   - Show the results

## Supported Intents

The system recognizes 5 types of queries:

1. **get_code**: Get the boat's code from Assets API
2. **get_status**: Get status from Last Position API
3. **get_text**: Get text information from Last Position API
4. **get_status_operation**: Get operational status from Operation API
5. **get_description**: Get description from Operation API

## API Endpoints

### GET /
- Returns the main chat interface

### POST /api/query
- Processes a text query
- **Request body**: `{ "query": "your question here" }`
- **Response**: Formatted result with boat information

### POST /api/voice
- Processes a voice recording
- **Request**: Multipart form data with audio file
- **Response**: Transcribed text

### GET /api/status
- Returns system status
- **Response**: `{ "initialized": true, "assets_count": 123 }`

## Configuration

### API Headers

The default API headers are configured in the retrieve modules:
- `x-integration-system-key`: Authentication key
- `x-phone-number`: Phone number identifier

### Whisper Model

By default, the system uses the "base" Whisper model for transcription. You can change this in `app.py`:

```python
transcribed_text = transcribe_audio(filepath, model_size="base")
```

Available models: tiny, base, small, medium, large

## Troubleshooting

### Voice Recording Not Working

1. **Check microphone permissions**: Ensure your browser has permission to access the microphone
2. **HTTPS requirement**: Some browsers require HTTPS for microphone access. For local development, this should work on localhost.

### System Not Initialized

- Check that the Assets API is accessible
- Verify your API credentials in `retrieve_assets.py`
- Check network connectivity

### Ollama Connection Error

- Ensure Ollama is running: `ollama serve`
- Verify Phi3 model is installed: `ollama list`
- Check if Phi3 is accessible: `ollama pull phi3:mini`

### Transcription Issues

- Ensure Whisper is installed: `pip install openai-whisper`
- The first transcription may take longer as the model loads
- Speak clearly and avoid background noise

## Performance Tips

1. **First-time loading**: The Whisper model loads on first voice input, which may take a few seconds
2. **Caching**: Assets are cached in `assets.json` for faster subsequent loads
3. **Fuzzy matching**: Set the threshold in main.py (default: 80% similarity)

## Browser Compatibility

- ✅ Chrome/Edge (Recommended)
- ✅ Firefox
- ✅ Safari
- ⚠️ Mobile browsers (voice input may have limitations)

## Security Notes

- This is a development server. For production, use a proper WSGI server like Gunicorn
- Voice recordings are temporarily saved and deleted after transcription
- API credentials are hardcoded for development - move to environment variables for production

## Credits

- **UI Design**: Inspired by WhatsApp Web
- **AI Model**: Phi3 Mini by Microsoft
- **Speech Recognition**: OpenAI Whisper
- **Fuzzy Matching**: RapidFuzz

## License

This project is for educational and development purposes.
