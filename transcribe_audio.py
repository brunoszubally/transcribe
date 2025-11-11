#!/usr/bin/env python3
"""
Audio Transcription Tool
Reads audio files from URLs in Excel, downloads them, and transcribes to Hungarian using ElevenLabs API
"""

import os
import sys
import pandas as pd
import requests
from pathlib import Path
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# Configuration
AUDIO_DIR = Path("audio_files")
TRANSCRIPTION_DIR = Path("transcriptions")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# Ensure directories exist
AUDIO_DIR.mkdir(exist_ok=True)
TRANSCRIPTION_DIR.mkdir(exist_ok=True)


def validate_api_key():
    """Validate that the ElevenLabs API key is set"""
    if not ELEVENLABS_API_KEY:
        print("❌ Error: ELEVENLABS_API_KEY not found in .env file")
        print("Please create a .env file with your API key:")
        print("ELEVENLABS_API_KEY=your_api_key_here")
        sys.exit(1)
    return True


def read_excel(file_path):
    """Read Excel file and return DataFrame"""
    try:
        df = pd.read_excel(file_path)
        print(f"✓ Excel file loaded: {len(df)} rows found")

        # Validate columns
        required_columns = ['name', 'url']
        if not all(col in df.columns for col in required_columns):
            print(f"❌ Error: Excel must have 'name' and 'url' columns")
            print(f"Found columns: {list(df.columns)}")
            sys.exit(1)

        return df
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        sys.exit(1)


def download_audio(url, filename):
    """Download audio file from URL"""
    file_path = AUDIO_DIR / filename

    # Skip if already downloaded
    if file_path.exists():
        print(f"  ⏭️  Already downloaded: {filename}")
        return file_path

    try:
        print(f"  ⬇️  Downloading: {filename}")
        response = requests.get(url, timeout=30, stream=True)
        response.raise_for_status()

        # Save file
        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"  ✓ Downloaded: {filename}")
        return file_path
    except Exception as e:
        print(f"  ❌ Error downloading {filename}: {e}")
        return None


def transcribe_audio(client, audio_path, audio_name):
    """Transcribe audio file using ElevenLabs API"""
    transcription_path = TRANSCRIPTION_DIR / f"{audio_name}.txt"

    # Skip if already transcribed
    if transcription_path.exists():
        print(f"  ⏭️  Already transcribed: {audio_name}")
        return transcription_path

    try:
        print(f"  🎙️  Transcribing: {audio_name}")

        with open(audio_path, 'rb') as audio_file:
            # Use ElevenLabs speech-to-text API
            result = client.speech_to_text.convert(
                audio=audio_file,
                model="whisper",
                language="hu"  # Hungarian language code
            )

        # Save transcription
        with open(transcription_path, 'w', encoding='utf-8') as f:
            f.write(result.text)

        print(f"  ✓ Transcribed: {audio_name}")
        return transcription_path
    except Exception as e:
        print(f"  ❌ Error transcribing {audio_name}: {e}")
        return None


def sanitize_filename(name):
    """Sanitize filename to remove invalid characters"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name


def main():
    """Main processing function"""
    print("=" * 60)
    print("🎵 Audio Transcription Tool - Hungarian")
    print("=" * 60)

    # Validate API key
    validate_api_key()

    # Check for Excel file argument
    if len(sys.argv) < 2:
        print("Usage: python transcribe_audio.py <excel_file.xlsx>")
        print("Example: python transcribe_audio.py audio_list.xlsx")
        sys.exit(1)

    excel_file = sys.argv[1]

    # Check if file exists
    if not os.path.exists(excel_file):
        print(f"❌ Error: File not found: {excel_file}")
        sys.exit(1)

    # Read Excel file
    print(f"\n📖 Reading Excel file: {excel_file}")
    df = read_excel(excel_file)

    # Initialize ElevenLabs client
    print(f"\n🔑 Initializing ElevenLabs client...")
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    print("✓ Client initialized")

    # Process each row
    print(f"\n🔄 Processing {len(df)} audio files...\n")

    success_count = 0
    error_count = 0

    for idx, row in df.iterrows():
        audio_name = sanitize_filename(str(row['name']))
        audio_url = str(row['url'])

        print(f"\n[{idx + 1}/{len(df)}] Processing: {audio_name}")
        print(f"  URL: {audio_url}")

        # Download audio
        audio_filename = f"{audio_name}.mp3"
        audio_path = download_audio(audio_url, audio_filename)

        if audio_path is None:
            error_count += 1
            continue

        # Transcribe audio
        transcription_path = transcribe_audio(client, audio_path, audio_name)

        if transcription_path:
            success_count += 1
        else:
            error_count += 1

        # Small delay to avoid rate limiting
        time.sleep(0.5)

    # Summary
    print("\n" + "=" * 60)
    print("📊 Processing Complete!")
    print("=" * 60)
    print(f"✓ Successful: {success_count}")
    print(f"❌ Errors: {error_count}")
    print(f"📁 Audio files: {AUDIO_DIR}/")
    print(f"📄 Transcriptions: {TRANSCRIPTION_DIR}/")
    print("=" * 60)


if __name__ == "__main__":
    main()
