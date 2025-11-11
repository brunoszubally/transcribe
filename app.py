#!/usr/bin/env python3
"""
Flask Backend for Audio Transcription Tool
Provides API endpoints for Excel upload, audio processing, and transcription download
"""

from flask import Flask, request, jsonify, send_file, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import pandas as pd
import requests
from pathlib import Path
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv
import time
import threading
import uuid
from datetime import datetime
import zipfile
import io

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['AUDIO_FOLDER'] = 'audio_files'
app.config['TRANSCRIPTION_FOLDER'] = 'transcriptions'

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

# Ensure directories exist
for folder in [app.config['UPLOAD_FOLDER'], app.config['AUDIO_FOLDER'], app.config['TRANSCRIPTION_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# In-memory storage for processing status
processing_jobs = {}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def sanitize_filename(name):
    """Sanitize filename to remove invalid characters"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name


def download_audio(url, filename):
    """Download audio file from URL"""
    file_path = Path(app.config['AUDIO_FOLDER']) / filename

    if file_path.exists():
        return file_path, "already_exists"

    try:
        response = requests.get(url, timeout=30, stream=True)
        response.raise_for_status()

        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return file_path, "downloaded"
    except Exception as e:
        return None, f"Error: {str(e)}"


def transcribe_audio(client, audio_path, audio_name):
    """Transcribe audio file using ElevenLabs API"""
    transcription_path = Path(app.config['TRANSCRIPTION_FOLDER']) / f"{audio_name}.txt"

    if transcription_path.exists():
        return transcription_path, "already_exists"

    try:
        with open(audio_path, 'rb') as audio_file:
            result = client.speech_to_text.convert(
                audio=audio_file,
                model="whisper",
                language="hu"
            )

        with open(transcription_path, 'w', encoding='utf-8') as f:
            f.write(result.text)

        return transcription_path, "transcribed"
    except Exception as e:
        return None, f"Error: {str(e)}"


def process_excel_file(job_id, excel_path):
    """Process Excel file in background thread"""
    job = processing_jobs[job_id]

    try:
        # Read Excel file
        df = pd.read_excel(excel_path)

        # Validate columns
        if 'name' not in df.columns or 'url' not in df.columns:
            job['status'] = 'error'
            job['error'] = "Excel must have 'name' and 'url' columns"
            return

        total_rows = len(df)
        job['total'] = total_rows
        job['status'] = 'processing'

        # Initialize ElevenLabs client
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

        # Process each row
        for idx, row in df.iterrows():
            audio_name = sanitize_filename(str(row['name']))
            audio_url = str(row['url'])

            job['current'] = idx + 1
            job['current_name'] = audio_name
            job['current_step'] = 'downloading'

            # Download audio
            audio_filename = f"{audio_name}.mp3"
            audio_path, download_status = download_audio(audio_url, audio_filename)

            if audio_path is None:
                job['errors'].append({
                    'name': audio_name,
                    'step': 'download',
                    'error': download_status
                })
                job['failed'] += 1
                continue

            # Transcribe audio
            job['current_step'] = 'transcribing'
            transcription_path, transcribe_status = transcribe_audio(client, audio_path, audio_name)

            if transcription_path:
                job['completed'] += 1
                job['files'].append({
                    'name': audio_name,
                    'transcription': str(transcription_path)
                })
            else:
                job['errors'].append({
                    'name': audio_name,
                    'step': 'transcription',
                    'error': transcribe_status
                })
                job['failed'] += 1

            time.sleep(0.5)  # Rate limiting

        job['status'] = 'completed'
        job['current_step'] = 'done'

    except Exception as e:
        job['status'] = 'error'
        job['error'] = str(e)


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('static', path)


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle Excel file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload .xlsx or .xls file'}), 400

    # Check API key
    if not ELEVENLABS_API_KEY:
        return jsonify({'error': 'ElevenLabs API key not configured. Please set ELEVENLABS_API_KEY in .env file'}), 500

    # Save file
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_filename = f"{timestamp}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(filepath)

    # Create processing job
    job_id = str(uuid.uuid4())
    processing_jobs[job_id] = {
        'id': job_id,
        'status': 'pending',
        'total': 0,
        'current': 0,
        'completed': 0,
        'failed': 0,
        'current_name': '',
        'current_step': '',
        'files': [],
        'errors': [],
        'created_at': datetime.now().isoformat()
    }

    # Start processing in background thread
    thread = threading.Thread(target=process_excel_file, args=(job_id, filepath))
    thread.daemon = True
    thread.start()

    return jsonify({
        'job_id': job_id,
        'message': 'File uploaded successfully. Processing started.'
    }), 200


@app.route('/api/status/<job_id>', methods=['GET'])
def get_status(job_id):
    """Get processing status"""
    if job_id not in processing_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = processing_jobs[job_id]

    # Calculate progress percentage
    progress = 0
    if job['total'] > 0:
        progress = int((job['current'] / job['total']) * 100)

    return jsonify({
        'job_id': job_id,
        'status': job['status'],
        'total': job['total'],
        'current': job['current'],
        'completed': job['completed'],
        'failed': job['failed'],
        'progress': progress,
        'current_name': job['current_name'],
        'current_step': job['current_step'],
        'errors': job['errors'],
        'error': job.get('error', None)
    }), 200


@app.route('/api/download/<job_id>', methods=['GET'])
def download_transcriptions(job_id):
    """Download all transcriptions as ZIP file"""
    if job_id not in processing_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = processing_jobs[job_id]

    if job['status'] != 'completed':
        return jsonify({'error': 'Processing not completed yet'}), 400

    if len(job['files']) == 0:
        return jsonify({'error': 'No transcriptions available'}), 404

    # Create ZIP file in memory
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_info in job['files']:
            transcription_path = file_info['transcription']
            if os.path.exists(transcription_path):
                zf.write(transcription_path, os.path.basename(transcription_path))

    memory_file.seek(0)

    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f'transcriptions_{job_id[:8]}.zip'
    )


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'api_key_configured': bool(ELEVENLABS_API_KEY)
    }), 200


if __name__ == '__main__':
    print("=" * 60)
    print("🎵 Audio Transcription Tool - Web Server")
    print("=" * 60)
    print(f"Server starting at: http://localhost:5000")
    print(f"API Key configured: {bool(ELEVENLABS_API_KEY)}")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
