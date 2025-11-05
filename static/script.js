// Boat Query System - Frontend JavaScript

let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;

// DOM Elements
const chatContainer = document.getElementById('chatContainer');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const voiceButton = document.getElementById('voiceButton');
const recordingIndicator = document.getElementById('recordingIndicator');
const loadingOverlay = document.getElementById('loadingOverlay');
const loadingText = document.getElementById('loadingText');
const statusText = document.getElementById('status');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkSystemStatus();
    setupEventListeners();
});

function setupEventListeners() {
    // Send message on button click
    sendButton.addEventListener('click', sendMessage);

    // Send message on Enter key
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Voice recording
    voiceButton.addEventListener('click', toggleRecording);
}

// Check system status
async function checkSystemStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();

        if (data.initialized) {
            statusText.textContent = `${data.assets_count} boats loaded`;
        } else {
            statusText.textContent = 'System not initialized';
        }
    } catch (error) {
        console.error('Error checking status:', error);
        statusText.textContent = 'Connection error';
    }
}

// Send text message
async function sendMessage() {
    const query = messageInput.value.trim();

    if (!query) return;

    // Add user message to chat
    addMessage(query, 'user');
    messageInput.value = '';

    // Show loading
    showLoading('Processing your query...');

    try {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });

        const data = await response.json();

        hideLoading();

        if (data.success) {
            addMessage(data.result.message, 'bot', data.result.type);
        } else {
            addMessage(`Error: ${data.error}`, 'bot', 'error');
        }
    } catch (error) {
        hideLoading();
        addMessage(`Connection error: ${error.message}`, 'bot', 'error');
    }
}

// Toggle voice recording
async function toggleRecording() {
    if (isRecording) {
        stopRecording();
    } else {
        startRecording();
    }
}

// Start voice recording
async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                channelCount: 1,
                sampleRate: 16000
            }
        });

        // Use webm format which is widely supported
        const options = { mimeType: 'audio/webm' };
        mediaRecorder = new MediaRecorder(stream, options);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            await sendVoiceMessage(audioBlob);

            // Stop all tracks
            stream.getTracks().forEach(track => track.stop());
        };

        mediaRecorder.start();
        isRecording = true;

        // Update UI
        voiceButton.classList.add('recording');
        recordingIndicator.style.display = 'flex';
        messageInput.disabled = true;
        sendButton.disabled = true;

    } catch (error) {
        console.error('Error accessing microphone:', error);
        addMessage('Error: Could not access microphone. Please check permissions.', 'bot', 'error');
    }
}

// Stop voice recording
function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;

        // Update UI
        voiceButton.classList.remove('recording');
        recordingIndicator.style.display = 'none';
        messageInput.disabled = false;
        sendButton.disabled = false;
    }
}

// Send voice message
async function sendVoiceMessage(audioBlob) {
    showLoading('Transcribing audio...');

    try {
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');

        const response = await fetch('/api/voice', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            // Show transcribed text as user message
            addMessage(`🎤 ${data.text}`, 'user');

            // Update loading text
            loadingText.textContent = 'Processing your query...';

            // Send the transcribed text as a query
            const queryResponse = await fetch('/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query: data.text })
            });

            const queryData = await queryResponse.json();

            hideLoading();

            if (queryData.success) {
                addMessage(queryData.result.message, 'bot', queryData.result.type);
            } else {
                addMessage(`Error: ${queryData.error}`, 'bot', 'error');
            }
        } else {
            hideLoading();
            addMessage(`Transcription error: ${data.error}`, 'bot', 'error');
        }
    } catch (error) {
        hideLoading();
        addMessage(`Error processing voice: ${error.message}`, 'bot', 'error');
    }
}

// Add message to chat
function addMessage(text, sender, type = 'success') {
    // Remove welcome message if it exists
    const welcomeMsg = chatContainer.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = `message-bubble ${type !== 'success' ? type : ''}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    // Convert markdown-like syntax to HTML
    const formattedText = formatMessageText(text);
    contentDiv.innerHTML = formattedText;

    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = getCurrentTime();

    bubbleDiv.appendChild(contentDiv);
    bubbleDiv.appendChild(timeDiv);
    messageDiv.appendChild(bubbleDiv);

    chatContainer.appendChild(messageDiv);
    scrollToBottom();
}

// Format message text (simple markdown-like formatting)
function formatMessageText(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') // Bold
        .replace(/\n/g, '<br>'); // Line breaks
}

// Show typing indicator
function showTypingIndicator() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';
    messageDiv.id = 'typingIndicator';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';

    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.innerHTML = '<span></span><span></span><span></span>';

    bubbleDiv.appendChild(typingDiv);
    messageDiv.appendChild(bubbleDiv);

    chatContainer.appendChild(messageDiv);
    scrollToBottom();
}

// Remove typing indicator
function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

// Show loading overlay
function showLoading(text = 'Processing...') {
    loadingText.textContent = text;
    loadingOverlay.style.display = 'flex';
}

// Hide loading overlay
function hideLoading() {
    loadingOverlay.style.display = 'none';
}

// Get current time
function getCurrentTime() {
    const now = new Date();
    const hours = now.getHours().toString().padStart(2, '0');
    const minutes = now.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}`;
}

// Scroll to bottom of chat
function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}
