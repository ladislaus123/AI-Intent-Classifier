"""
Flask web server for Boat Query System
WhatsApp-inspired chat interface with voice input support
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from main import BoatQuerySystem
import os
from werkzeug.utils import secure_filename
import wave
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize the boat query system
system = BoatQuerySystem()
system_initialized = False

# Whisper model state
whisper_model_loaded = False


def initialize_system():
    """Initialize the boat query system (load assets)"""
    global system_initialized
    if not system_initialized:
        print("Initializing Boat Query System...")
        success = system.load_assets()
        if success:
            system_initialized = True
            print("System initialized successfully")
        else:
            print("Failed to initialize system")
        return success
    return True


def preload_whisper_model():
    """Preload the Whisper large model for fast transcription"""
    global whisper_model_loaded
    if not whisper_model_loaded:
        try:
            print("Preloading Whisper large model...")
            from voice import get_whisper_model
            get_whisper_model(model_size="large")
            whisper_model_loaded = True
            print("Whisper model loaded successfully")
            return True
        except Exception as e:
            print(f"Failed to preload Whisper model: {e}")
            return False
    return True


@app.route('/')
def index():
    """Serve the main chat interface"""
    return render_template('index.html')


@app.route('/api/query', methods=['POST'])
def process_query():
    """Process a text query from the user"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()

        if not query:
            return jsonify({
                'success': False,
                'error': 'Query cannot be empty'
            }), 400

        # Ensure system is initialized
        if not initialize_system():
            return jsonify({
                'success': False,
                'error': 'System not initialized. Please check API connection.'
            }), 500

        # Process the query
        result = system.process_query(query)

        # Format the response
        response = format_response(result)

        return jsonify({
            'success': True,
            'result': response
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/voice', methods=['POST'])
def process_voice():
    """Process a voice recording and transcribe it"""
    try:
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No audio file provided'
            }), 400

        audio_file = request.files['audio']

        if audio_file.filename == '':
            return jsonify({
                'success': False,
                'error': 'Empty filename'
            }), 400

        # Get language from form data
        language = request.form.get('language', 'en')

        # Map language codes to Whisper language codes
        whisper_lang_map = {
            'en': 'en',
            'pt': 'pt',
            'es': 'es'
        }
        whisper_language = whisper_lang_map.get(language, 'en')

        # Save the audio file (browser sends webm format)
        webm_filename = secure_filename('voice_input.webm')
        webm_filepath = os.path.join(app.config['UPLOAD_FOLDER'], webm_filename)
        audio_file.save(webm_filepath)

        # Convert to WAV using ffmpeg or use directly with Whisper
        # Whisper can handle various formats including webm
        try:
            from voice import transcribe_audio

            print(f"Transcribing audio file: {webm_filepath}")
            print(f"File size: {os.path.getsize(webm_filepath)} bytes")
            print(f"Language: {whisper_language}")

            # Whisper can transcribe webm directly with language hint
            # Using 'large' model for best accuracy
            transcribed_text = transcribe_audio(webm_filepath, model_size="large", language=whisper_language)

            print(f"Transcription result: {transcribed_text}")

            # Clean up the audio file
            if os.path.exists(webm_filepath):
                os.remove(webm_filepath)

            if not transcribed_text:
                return jsonify({
                    'success': False,
                    'error': 'Failed to transcribe audio - no text returned'
                }), 500

            return jsonify({
                'success': True,
                'text': transcribed_text
            })

        except Exception as e:
            print(f"Error during transcription: {str(e)}")
            import traceback
            traceback.print_exc()

            # Clean up on error
            if os.path.exists(webm_filepath):
                os.remove(webm_filepath)
            raise e

    except Exception as e:
        print(f"Error in process_voice: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get system status"""
    return jsonify({
        'initialized': system_initialized,
        'assets_count': len(system.assets) if system_initialized else 0
    })


def format_response(result):
    """Format the query result for display in the chat interface"""
    if 'error' in result:
        return {
            'type': 'error',
            'message': result['error']
        }

    # Handle list_fleet intent
    if result.get('intent') == 'list_fleet':
        boat_names = result.get('boat_names', [])
        total = result.get('total_boats', 0)

        message_parts = [f"🚢 **Your Fleet ({total} boats)**", ""]
        for i, name in enumerate(boat_names, 1):
            message_parts.append(f"{i}. {name}")

        return {
            'type': 'success',
            'message': '\n'.join(message_parts),
            'data': {
                'intent': 'list_fleet',
                'boat_names': boat_names,
                'total_boats': total
            }
        }

    if not result.get('boat_found'):
        return {
            'type': 'warning',
            'message': result.get('warning', 'Boat not found')
        }

    # Build the response message
    boat_info = result.get('boat_info', {})
    intent = result.get('intent')
    match_type = result.get('match_type', 'exact')
    similarity = result.get('similarity_score', 100)

    # Start with boat info
    message_parts = []

    # Don't show fuzzy match information to user - just show the matched boat
    message_parts.append(f"🚢 **{boat_info.get('name', 'N/A')}**")
    message_parts.append(f"📝 Code: {boat_info.get('code', 'N/A')}")
    message_parts.append(f"🆔 ID: {boat_info.get('id', 'N/A')}")

    # Add intent-specific result
    if 'result' in result and result['result']:
        message_parts.append("")
        result_data = result['result']

        if intent == 'get_location':
            # Display status and text from lastposition API
            status = result_data.get('status', 'N/A')
            text = result_data.get('text', 'N/A')
            link = result_data.get('link', '')

            message_parts.append(f"📊 Status: **{status}**")
            message_parts.append("")
            message_parts.append(f"💬 {text}")
            if link:
                message_parts.append("")
                message_parts.append(f"🔗 Link: {link}")

        elif intent == 'get_operation':
            # Display status and operation from statusoperation API
            status = result_data.get('status', 'N/A')
            operation = result_data.get('operation', 'N/A')

            message_parts.append(f"⚙️ Operation Status: **{status}**")
            message_parts.append(f"📄 Operation: {operation}")

    # Add warning if data not available
    elif 'warning' in result:
        message_parts.append("")
        message_parts.append(f"⚠️ {result['warning']}")

    # Add additional data preview if available
    if 'operation_data' in result:
        message_parts.append("")
        message_parts.append("🔧 Operation Data Available")
    elif 'position_data' in result:
        message_parts.append("")
        message_parts.append("📍 Position Data Available")

    return {
        'type': 'success',
        'message': '\n'.join(message_parts),
        'data': {
            'boat_info': boat_info,
            'intent': intent,
            'match_type': match_type,
            'has_operation_data': 'operation_data' in result,
            'has_position_data': 'position_data' in result
        }
    }


def get_local_ip():
    """Get the local IP address for network access"""
    import socket
    try:
        # Create a socket to determine the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Connect to a public DNS server (doesn't actually send data)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "Unable to determine"


if __name__ == '__main__':
    print("=" * 60)
    print("BOAT QUERY SYSTEM - Web Interface")
    print("Powered by Phi3 Mini + Flask")
    print("=" * 60)

    # Initialize system on startup
    initialize_system()

    # Preload Whisper model for fast transcription
    preload_whisper_model()

    # Get local IP for mobile access
    local_ip = get_local_ip()

    print("\nStarting web server...")
    print("\nAccess the application at:")
    print(f"  Local:   http://localhost:5000")
    print(f"  Network: http://{local_ip}:5000")
    print("\nTo access from your phone:")
    print(f"  1. Connect your phone to the same WiFi network")
    print(f"  2. Open: http://{local_ip}:5000")
    print("=" * 60)

    # Run with use_reloader=False to prevent continuous reloading
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
