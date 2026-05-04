#!/usr/bin/env python3
"""
YouTube/Media to Groq Whisper Transcriber

Transcribes audio from YouTube videos or local video/audio files using Groq's Whisper model.
Optionally supports speaker diarization using AssemblyAI's multi-speaker recognition.
Can identify speakers by name using AI analysis via OpenRouter and Gemini 2.0 Flash.
Handles large files by splitting them into chunks.
Supports: YouTube URLs, MP4, AVI, MOV, MKV, MP3, WAV, M4A, FLAC, and more.
Requires: yt-dlp, groq, ffmpeg, pydub, requests
Optional: assemblyai (for speaker diarization)
"""

import os
import sys
import tempfile
from pathlib import Path
from groq import Groq
import yt_dlp
import argparse
from pydub import AudioSegment
import math
import json
import requests
import re
try:
    import assemblyai as aai
except ImportError:
    aai = None

def setup_groq_client(api_key=None):
    """Initialize Groq client with API key"""
    if not api_key:
        api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        print("❌ Error: GROQ_API_KEY not found!")
        print("Set it as environment variable or pass with --api-key")
        print("Get your API key from: https://console.groq.com/keys")
        sys.exit(1)

    return Groq(api_key=api_key)

def setup_assemblyai_client(api_key=None):
    """Initialize AssemblyAI client with API key"""
    if not aai:
        print("❌ Error: assemblyai package not installed!")
        print("Install it with: pip install assemblyai")
        sys.exit(1)

    if not api_key:
        api_key = os.environ.get("ASSEMBLYAI_API_KEY")

    if not api_key:
        print("❌ Error: ASSEMBLYAI_API_KEY not found!")
        print("Set it as environment variable or pass with --assemblyai-key")
        print("Get your API key from: https://www.assemblyai.com/")
        sys.exit(1)

    aai.settings.api_key = api_key
    return True

def setup_openrouter(api_key=None):
    """Setup OpenRouter API key"""
    if not api_key:
        api_key = os.environ.get("OPENROUTER_API_KEY")

    if not api_key:
        print("❌ Error: OPENROUTER_API_KEY not found!")
        print("Set it as environment variable or pass with --openrouter-key")
        return None

    return api_key

def download_youtube_audio(url, output_dir=None, quality="48"):
    """Download audio from YouTube video"""
    if not output_dir:
        output_dir = tempfile.gettempdir()
    
    # Configure yt-dlp options
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': quality,
        }],
        'quiet': True,  # Suppress most output
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"📥 Downloading audio from: {url}")
            
            # Get video info first
            info = ydl.extract_info(url, download=False)
            video_title = info.get('title', 'Unknown')
            duration = info.get('duration', 0)
            
            print(f"🎬 Title: {video_title}")
            if duration:
                print(f"⏱️  Duration: {duration//60}:{duration%60:02d}")
            
            # Download the audio
            ydl.download([url])
            
            # Find the downloaded file
            safe_title = ydl.prepare_filename(info)
            audio_file = Path(safe_title).with_suffix('.mp3')
            
            if audio_file.exists():
                return str(audio_file), video_title
            else:
                # Try to find any mp3 file in the output directory
                mp3_files = list(Path(output_dir).glob("*.mp3"))
                if mp3_files:
                    return str(mp3_files[-1]), video_title  # Return the most recent
                else:
                    raise Exception("Downloaded audio file not found")
                    
    except Exception as e:
        print(f"❌ Error downloading audio: {str(e)}")
        return None, None

def process_local_file(file_path, output_dir=None, quality="48"):
    """Process local video or audio file to MP3 format"""
    if not output_dir:
        output_dir = tempfile.gettempdir()
    
    file_path = Path(file_path)
    if not file_path.exists():
        print(f"❌ Error: File not found: {file_path}")
        return None, None
    
    file_name = file_path.stem
    file_ext = file_path.suffix.lower()
    
    # Lists of supported formats
    audio_formats = {'.mp3', '.wav', '.m4a', '.flac', '.aac', '.ogg', '.wma', '.opus'}
    video_formats = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv', '.m4v', '.mpg', '.mpeg'}
    
    try:
        if file_ext in audio_formats:
            print(f"🎵 Processing audio file: {file_path.name}")
            
            # If already MP3, potentially just copy or re-encode
            if file_ext == '.mp3':
                # Check if we need to re-encode for quality/size
                file_size_mb = file_path.stat().st_size / (1024 * 1024)
                if file_size_mb <= 20:  # If already small enough, use as-is
                    print(f"✅ Using existing MP3 file ({file_size_mb:.1f}MB)")
                    return str(file_path), file_name
                else:
                    # Re-encode to lower quality
                    output_path = Path(output_dir) / f"{file_name}_converted.mp3"
            else:
                # Convert to MP3
                output_path = Path(output_dir) / f"{file_name}.mp3"
            
            # Convert using pydub
            audio = AudioSegment.from_file(str(file_path))
            audio.export(str(output_path), format="mp3", bitrate=f"{quality}k")
            print(f"✅ Converted to MP3: {output_path.name}")
            return str(output_path), file_name
            
        elif file_ext in video_formats:
            print(f"🎬 Extracting audio from video: {file_path.name}")
            
            # Extract audio from video
            output_path = Path(output_dir) / f"{file_name}.mp3"
            
            # Use pydub with ffmpeg to extract audio
            video = AudioSegment.from_file(str(file_path))
            video.export(str(output_path), format="mp3", bitrate=f"{quality}k")
            print(f"✅ Extracted audio to: {output_path.name}")
            return str(output_path), file_name
            
        else:
            print(f"❌ Error: Unsupported file format: {file_ext}")
            print(f"Supported audio formats: {', '.join(sorted(audio_formats))}")
            print(f"Supported video formats: {', '.join(sorted(video_formats))}")
            return None, None
            
    except Exception as e:
        print(f"❌ Error processing file: {str(e)}")
        print("💡 Make sure you have ffmpeg installed: https://ffmpeg.org/download.html")
        return None, None

def split_audio_file(audio_path, max_size_mb=20, output_dir=None):
    """Split audio file into chunks that fit within size limit"""
    if not output_dir:
        output_dir = Path(audio_path).parent
    
    file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)
    
    if file_size_mb <= max_size_mb:
        return [audio_path]  # No splitting needed
    
    print(f"📁 File is {file_size_mb:.1f}MB, splitting into chunks...")
    
    try:
        audio = AudioSegment.from_mp3(audio_path)
        duration_ms = len(audio)
        
        # Calculate chunk duration to stay under size limit
        num_chunks = math.ceil(file_size_mb / max_size_mb)
        chunk_duration_ms = duration_ms // num_chunks
        
        chunks = []
        base_name = Path(audio_path).stem
        
        for i in range(num_chunks):
            start_ms = i * chunk_duration_ms
            end_ms = min((i + 1) * chunk_duration_ms, duration_ms)
            
            chunk = audio[start_ms:end_ms]
            chunk_path = os.path.join(output_dir, f"{base_name}_chunk_{i+1:02d}.mp3")
            
            chunk.export(chunk_path, format="mp3", bitrate="48k")
            chunks.append(chunk_path)
            
            chunk_size_mb = os.path.getsize(chunk_path) / (1024 * 1024)
            duration_min = (end_ms - start_ms) / 60000
            print(f"  📄 Chunk {i+1}/{num_chunks}: {duration_min:.1f}min, {chunk_size_mb:.1f}MB")
        
        return chunks
        
    except Exception as e:
        print(f"❌ Error splitting audio: {str(e)}")
        print("💡 Try installing pydub: pip install pydub")
        return [audio_path]  # Return original file if splitting fails

def format_timestamp(seconds, format_type="srt"):
    """Convert seconds to timestamp format (SRT or VTT)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)

    if format_type == "vtt":
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
    else:  # srt
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def format_timestamp_from_ms(milliseconds, format_type="srt"):
    """Convert milliseconds to timestamp format (SRT or VTT)"""
    return format_timestamp(milliseconds / 1000, format_type)

def format_segments_with_timestamps(segments, speaker_mapping=None):
    """Format transcript segments with inline timestamps"""
    output_lines = []

    for segment in segments:
        # Format timestamp as [MM:SS] or [HH:MM:SS] for longer content
        seconds = segment['start']
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            timestamp = f"[{hours:02d}:{minutes:02d}:{secs:02d}]"
        else:
            timestamp = f"[{minutes:02d}:{secs:02d}]"

        # Add text with speaker label if available
        text = segment['text'].strip()
        if 'speaker' in segment and segment['speaker']:
            speaker_label = f"[Speaker {segment['speaker']}]"

            # Apply speaker mapping if provided
            if speaker_mapping and speaker_label in speaker_mapping:
                speaker_name = speaker_mapping[speaker_label]
                output_lines.append(f"{timestamp} {speaker_name}: {text}")
            else:
                output_lines.append(f"{timestamp} Speaker {segment['speaker']}: {text}")
        else:
            output_lines.append(f"{timestamp} {text}")

    return "\n".join(output_lines)

def transcribe_audio_chunks(client, audio_files, model="whisper-large-v3", with_timestamps=False):
    """Transcribe multiple audio files and combine results"""
    full_transcription = ""
    all_segments = []
    cumulative_duration = 0

    for i, audio_file in enumerate(audio_files, 1):
        print(f"🎤 Transcribing chunk {i}/{len(audio_files)}...")

        try:
            with open(audio_file, "rb") as file:
                if with_timestamps:
                    # Request verbose JSON format with segment timestamps
                    transcription = client.audio.transcriptions.create(
                        file=(audio_file, file.read()),
                        model=model,
                        response_format="verbose_json",
                        timestamp_granularities=["segment"]
                    )

                    # Extract text and segments
                    if hasattr(transcription, 'text'):
                        full_transcription += transcription.text
                        if len(audio_files) > 1:
                            full_transcription += "\n\n"

                    # Adjust segment timestamps for chunks
                    if hasattr(transcription, 'segments'):
                        for segment in transcription.segments:
                            adjusted_segment = {
                                'start': segment['start'] + cumulative_duration,
                                'end': segment['end'] + cumulative_duration,
                                'text': segment['text']
                            }
                            all_segments.append(adjusted_segment)

                        # Update cumulative duration for next chunk
                        if transcription.segments:
                            cumulative_duration = all_segments[-1]['end']
                else:
                    # Simple text transcription
                    transcription = client.audio.transcriptions.create(
                        file=(audio_file, file.read()),
                        model=model,
                        response_format="text"
                    )

                    if transcription:
                        full_transcription += transcription
                        if len(audio_files) > 1:
                            full_transcription += "\n\n"

        except Exception as e:
            print(f"❌ Error transcribing chunk {i}: {str(e)}")
            continue

    if with_timestamps:
        return (full_transcription if full_transcription else None, all_segments if all_segments else None)
    else:
        return full_transcription if full_transcription else None

def transcribe_with_assemblyai(audio_file, model="best", with_timestamps=False):
    """Transcribe audio file using AssemblyAI with speaker diarization"""
    print("🎤 Transcribing with AssemblyAI (speaker diarization enabled)...")

    try:
        # Configure transcription with speaker labels
        config = aai.TranscriptionConfig(
            speaker_labels=True,
            speech_model=aai.SpeechModel.best if model == "best" else aai.SpeechModel.nano
        )

        # Upload and transcribe
        transcriber = aai.Transcriber()
        transcript = transcriber.transcribe(audio_file, config)

        # Wait for transcription to complete
        if transcript.status == "error":
            print(f"❌ Error during transcription: {transcript.error}")
            return None if not with_timestamps else (None, None)

        # Format output with speaker labels
        formatted_output = []
        segments = []
        current_speaker = None

        if hasattr(transcript, 'utterances') and transcript.utterances:
            for utterance in transcript.utterances:
                speaker_label = f"Speaker {utterance.speaker}"

                # Add speaker label when speaker changes
                if speaker_label != current_speaker:
                    formatted_output.append(f"\n[{speaker_label}]")
                    current_speaker = speaker_label

                formatted_output.append(utterance.text)

                # Collect segment data with timestamps if requested
                if with_timestamps:
                    segments.append({
                        'start': utterance.start / 1000,  # Convert ms to seconds
                        'end': utterance.end / 1000,      # Convert ms to seconds
                        'text': utterance.text,
                        'speaker': utterance.speaker
                    })

            transcription_text = "\n".join(formatted_output)
            if with_timestamps:
                return (transcription_text, segments)
            else:
                return transcription_text
        else:
            # Fallback to regular text if no utterances
            print("⚠️  No speaker information available, returning plain transcript")
            if with_timestamps:
                return (transcript.text, None)
            else:
                return transcript.text

    except Exception as e:
        print(f"❌ Error transcribing with AssemblyAI: {str(e)}")
        return None if not with_timestamps else (None, None)

def identify_speakers_from_transcript(transcript_text, openrouter_key=None):
    """Use Gemini 2.0 Flash via OpenRouter to identify speakers from transcript"""
    api_key = openrouter_key or setup_openrouter()
    if not api_key:
        return None
    
    print("🤖 Identifying speakers using AI...")
    
    # Create the prompt
    prompt = """Analyze this conversation transcript and identify who each speaker is based on context clues, names mentioned, and conversation content.

The transcript uses generic labels like [Speaker A], [Speaker B], etc. Your task is to determine the actual names or identities of these speakers.

TRANSCRIPT:
{}

Based on the conversation, create a mapping of speaker labels to their actual names/identities. 

IMPORTANT: In your speaker_mapping, use the EXACT format "[Speaker A]", "[Speaker B]", etc. as the keys (including the square brackets).

If a name cannot be determined with reasonable confidence, use a descriptive identifier like "Interviewer", "Host", "Presenter", "Unknown", etc.

Return your analysis as a JSON object with speaker mappings.""".format(transcript_text)
    
    # API request with structured output
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Define the JSON schema for structured output
    json_schema = {
        "name": "speaker_identification",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "speaker_mapping": {
                    "type": "object",
                    "description": "Mapping of speaker labels (e.g., '[Speaker A]') to identified names",
                    "additionalProperties": {
                        "type": "string"
                    }
                },
                "confidence_notes": {
                    "type": "string",
                    "description": "Notes about identification confidence or reasoning"
                }
            },
            "required": ["speaker_mapping"],
            "additionalProperties": False
        }
    }
    
    data = {
        "model": "google/gemini-2.0-flash-001",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": json_schema
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        if 'choices' in result and len(result['choices']) > 0:
            content = result['choices'][0]['message']['content']
            parsed = json.loads(content)
            
            # Display the mapping
            print("\n📋 Speaker Identification Results:")
            for speaker, name in parsed['speaker_mapping'].items():
                print(f"  {speaker} → {name}")
            
            if 'confidence_notes' in parsed and parsed['confidence_notes']:
                print(f"\n💭 Notes: {parsed['confidence_notes']}")
            
            return parsed['speaker_mapping']
        else:
            print("❌ No response from AI")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ API request error: {str(e)}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing AI response: {str(e)}")
        return None
    except Exception as e:
        print(f"❌ Error identifying speakers: {str(e)}")
        return None

def review_speaker_mapping(speaker_mapping):
    """Allow user to review and modify speaker mappings interactively"""
    if not speaker_mapping:
        return speaker_mapping
    
    print("\n🔍 Review Speaker Mappings")
    print("="*40)
    print("Press Enter to accept, or type a new name to change it.")
    print("Type 'skip' to keep the generic label.\n")
    
    reviewed_mapping = {}
    
    # Sort speakers for consistent ordering
    sorted_speakers = sorted(speaker_mapping.items())
    
    for speaker_label, identified_name in sorted_speakers:
        while True:
            print(f"\n{speaker_label} → {identified_name}")
            user_input = input("New name (or Enter to accept): ").strip()
            
            if user_input == "":
                # User pressed Enter, accept the current mapping
                reviewed_mapping[speaker_label] = identified_name
                print(f"✓ Accepted: {speaker_label} → {identified_name}")
                break
            elif user_input.lower() == "skip":
                # User wants to keep the generic label
                print(f"✓ Skipped: keeping {speaker_label}")
                # Don't add to mapping, so it won't be replaced
                break
            else:
                # User provided a new name
                reviewed_mapping[speaker_label] = user_input
                print(f"✓ Changed: {speaker_label} → {user_input}")
                break
    
    print("\n✅ Review complete!")
    return reviewed_mapping

def apply_speaker_mapping(transcript_text, speaker_mapping):
    """Replace generic speaker labels with identified names"""
    if not speaker_mapping:
        return transcript_text
    
    result = transcript_text
    
    # Sort by speaker label length (descending) to avoid partial replacements
    sorted_speakers = sorted(speaker_mapping.items(), key=lambda x: len(x[0]), reverse=True)
    
    for speaker_label, name in sorted_speakers:
        # Check if the label already has brackets
        if speaker_label.startswith('[') and speaker_label.endswith(']'):
            # Label already has brackets, use as-is
            pattern = re.escape(speaker_label)
            replacement = f"[{name}]"
        else:
            # Add brackets to the pattern
            pattern = f"\\[{re.escape(speaker_label)}\\]"
            replacement = f"[{name}]"
        
        result = re.sub(pattern, replacement, result)
    
    return result

def save_transcription(transcription, output_file=None, video_title="transcription", segments=None, with_timestamps=False, speaker_mapping=None):
    """Save transcription to file, optionally with timestamps"""
    if not output_file:
        # Create safe filename from video title
        safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        output_file = f"{safe_title}_transcript.txt"

    try:
        # Save regular transcription
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(transcription)
        print(f"💾 Transcription saved to: {output_file}")

        # Save timestamped version if segments are provided
        if segments and with_timestamps:
            # Determine timestamped file name
            if output_file.endswith('.txt'):
                timestamp_file = output_file.replace('.txt', '_timestamped.txt')
            else:
                timestamp_file = output_file + '_timestamped.txt'

            # Format and save timestamped version
            timestamped_content = format_segments_with_timestamps(segments, speaker_mapping)
            with open(timestamp_file, 'w', encoding='utf-8') as f:
                f.write(timestamped_content)
            print(f"⏱️  Timestamped transcript saved to: {timestamp_file}")

        return output_file
    except Exception as e:
        print(f"❌ Error saving transcription: {str(e)}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Transcribe YouTube videos or local video/audio files using Groq Whisper")
    parser.add_argument("url", nargs="?", help="YouTube video URL")
    parser.add_argument("--file", "-f", help="Local video or audio file to transcribe")
    parser.add_argument("--api-key", help="Groq API key (or set GROQ_API_KEY env var)")
    parser.add_argument("--model", default="whisper-large-v3", 
                       choices=["whisper-large-v3", "whisper-large-v3-turbo"],
                       help="Whisper model to use")
    parser.add_argument("--output", "-o", help="Output file for transcription")
    parser.add_argument("--keep-audio", action="store_true", 
                       help="Keep downloaded audio file after transcription")
    parser.add_argument("--audio-dir", help="Directory to download audio (default: temp)")
    parser.add_argument("--quality", default="48", 
                       choices=["32", "48", "64", "96", "128", "192"],
                       help="Audio quality in kbps (lower = smaller file)")
    parser.add_argument("--max-chunk-size", type=int, default=20,
                       help="Maximum chunk size in MB (default: 20)")
    parser.add_argument("--keep-chunks", action="store_true",
                       help="Keep audio chunks after transcription")
    parser.add_argument("--speakers", action="store_true",
                       help="Use AssemblyAI for speaker diarization (requires ASSEMBLYAI_API_KEY)")
    parser.add_argument("--assemblyai-key", help="AssemblyAI API key (or set ASSEMBLYAI_API_KEY env var)")
    parser.add_argument("--openrouter-key", help="OpenRouter API key for speaker identification (or set OPENROUTER_API_KEY env var)")
    parser.add_argument("--identify-speakers-file", help="Identify speakers in an existing transcript file (standalone mode)")
    parser.add_argument("--no-review", action="store_true", help="Skip interactive review of speaker mappings")
    parser.add_argument("--save-generic", action="store_true", help="Always save generic transcript with Speaker A/B/C labels when using speaker diarization")
    parser.add_argument("--timestamps", action="store_true", help="Add inline timestamps to the transcript (saves additional _timestamped.txt file)")
    
    args = parser.parse_args()
    
    # Check for standalone speaker identification mode
    if args.identify_speakers_file:
        print("🚀 Speaker Identification Mode")
        print("=" * 40)
        
        # Read the transcript file
        try:
            with open(args.identify_speakers_file, 'r', encoding='utf-8') as f:
                transcript_text = f.read()
            
            # Identify speakers
            speaker_mapping = identify_speakers_from_transcript(transcript_text, args.openrouter_key)
            
            if speaker_mapping:
                # Allow user to review and modify mappings unless --no-review is set
                if args.no_review:
                    reviewed_mapping = speaker_mapping
                else:
                    reviewed_mapping = review_speaker_mapping(speaker_mapping)
                
                if reviewed_mapping:
                    # Apply the reviewed mapping
                    updated_transcript = apply_speaker_mapping(transcript_text, reviewed_mapping)
                    
                    # Determine output file name
                    if args.output:
                        # Ensure .txt extension
                        if not args.output.endswith('.txt'):
                            output_file = args.output + '.txt'
                        else:
                            output_file = args.output
                    else:
                        output_file = args.identify_speakers_file.replace('.txt', '_identified.txt')
                    
                    # Save the identified version
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(updated_transcript)
                    
                    print(f"\n✅ Updated transcript saved to: {output_file}")
                    
                    # Save generic version if requested
                    if args.save_generic:
                        if output_file.endswith('.txt'):
                            generic_output = output_file.replace('.txt', '_generic.txt')
                        else:
                            generic_output = output_file + '_generic.txt'
                        with open(generic_output, 'w', encoding='utf-8') as f:
                            f.write(transcript_text)
                        print(f"💾 Generic transcript saved to: {generic_output}")
                else:
                    print("\n⚠️  No mappings to apply after review")
            else:
                print("\n❌ Failed to identify speakers")
                
        except Exception as e:
            print(f"❌ Error processing transcript file: {str(e)}")
        
        sys.exit(0)
    
    # Validate that either URL or file is provided
    if not args.url and not args.file:
        parser.error("Please provide either a YouTube URL or use --file for a local file")
    
    if args.url and args.file:
        parser.error("Please provide either a YouTube URL or a local file, not both")
    
    print("🚀 YouTube/Media to Groq Whisper Transcriber")
    print("=" * 40)
    
    # Setup appropriate client based on transcription method
    if args.speakers:
        # Setup AssemblyAI for speaker diarization
        setup_assemblyai_client(args.assemblyai_key)
        client = None
    else:
        # Setup Groq client for regular transcription
        client = setup_groq_client(args.api_key)
    
    # Process input (YouTube URL or local file)
    if args.url:
        # Download audio from YouTube
        audio_file, video_title = download_youtube_audio(args.url, args.audio_dir, args.quality)
        if not audio_file:
            sys.exit(1)
    else:
        # Process local file
        audio_file, video_title = process_local_file(args.file, args.audio_dir, args.quality)
        if not audio_file:
            sys.exit(1)
    
    # Track files for cleanup (but not the original local file if used directly)
    is_original_local_file = args.file and audio_file == args.file
    audio_files_to_cleanup = [] if is_original_local_file else [audio_file]
    
    try:
        # Check file size and split if necessary
        file_size = os.path.getsize(audio_file)
        file_size_mb = file_size / (1024 * 1024)
        print(f"📁 Audio file size: {file_size_mb:.1f} MB")
        
        # Handle transcription based on method
        segments = None  # Will hold timestamp segments if requested

        if args.speakers:
            # AssemblyAI handles large files automatically, no need to split
            if args.timestamps:
                transcription, segments = transcribe_with_assemblyai(audio_file, args.model, with_timestamps=True)
            else:
                transcription = transcribe_with_assemblyai(audio_file, args.model)
        else:
            # Split audio if too large for Groq
            audio_chunks = split_audio_file(audio_file, args.max_chunk_size, args.audio_dir)
            audio_files_to_cleanup.extend(audio_chunks)

            if len(audio_chunks) > 1:
                print(f"🔪 Split into {len(audio_chunks)} chunks")

            # Transcribe all chunks with Groq
            if args.timestamps:
                transcription, segments = transcribe_audio_chunks(client, audio_chunks, args.model, with_timestamps=True)
            else:
                transcription = transcribe_audio_chunks(client, audio_chunks, args.model)
        
        if transcription:
            print("✅ Transcription completed!")
            
            # If speaker diarization was used, try to identify speakers
            if args.speakers and '[Speaker' in transcription:
                speaker_mapping = identify_speakers_from_transcript(transcription, args.openrouter_key)
                
                if speaker_mapping:
                    # Allow user to review and modify mappings unless --no-review is set
                    if args.no_review:
                        reviewed_mapping = speaker_mapping
                    else:
                        reviewed_mapping = review_speaker_mapping(speaker_mapping)
                    
                    if reviewed_mapping:
                        # Apply speaker names to transcript
                        identified_transcription = apply_speaker_mapping(transcription, reviewed_mapping)
                        
                        # Handle output file naming
                        if args.output:
                            # Ensure output has .txt extension
                            if not args.output.endswith('.txt'):
                                output_file = args.output + '.txt'
                            else:
                                output_file = args.output
                            
                            # Save identified version
                            save_transcription(identified_transcription, output_file, video_title,
                                             segments, args.timestamps, reviewed_mapping)

                            # Always save generic version when output is specified (for backward compatibility)
                            # or when explicitly requested
                            if True:  # Always save both when output is specified
                                if output_file.endswith('.txt'):
                                    generic_output = output_file.replace('.txt', '_generic.txt')
                                else:
                                    generic_output = output_file + '_generic.txt'
                                save_transcription(transcription, generic_output, video_title,
                                                 segments, args.timestamps, None)  # No speaker mapping for generic version
                                print(f"💾 Generic transcript saved to: {generic_output}")
                        else:
                            # Save identified version with auto-generated name
                            identified_file = save_transcription(identified_transcription, None, video_title,
                                                               segments, args.timestamps, reviewed_mapping)

                            # Save generic version if requested
                            if args.save_generic and identified_file:
                                generic_output = identified_file.replace('.txt', '_generic.txt')
                                save_transcription(transcription, generic_output, video_title,
                                                 segments, args.timestamps, None)  # No speaker mapping for generic version
                                print(f"💾 Generic transcript saved to: {generic_output}")
                        
                        # Display identified transcript
                        print("\n" + "="*50)
                        print("TRANSCRIPTION (with identified speakers):")
                        print("="*50)
                        print(identified_transcription)
                        print("="*50)
                    else:
                        # User skipped all mappings
                        print("\n" + "="*50)
                        print("TRANSCRIPTION:")
                        print("="*50)
                        print(transcription)
                        print("="*50)
                        save_transcription(transcription, args.output, video_title,
                                         segments, args.timestamps, None)
                else:
                    # Fallback to generic transcript
                    print("\n" + "="*50)
                    print("TRANSCRIPTION:")
                    print("="*50)
                    print(transcription)
                    print("="*50)
                    save_transcription(transcription, args.output, video_title,
                                     segments, args.timestamps, None)
            else:
                # No speaker diarization or identification
                print("\n" + "="*50)
                print("TRANSCRIPTION:")
                print("="*50)
                print(transcription)
                print("="*50)
                save_transcription(transcription, args.output, video_title,
                                 segments, args.timestamps, None)
        
    finally:
        # Cleanup audio files unless requested to keep
        if not args.keep_audio and not args.keep_chunks:
            for audio_file_path in audio_files_to_cleanup:
                if os.path.exists(audio_file_path):
                    try:
                        os.remove(audio_file_path)
                        print(f"🗑️  Cleaned up: {Path(audio_file_path).name}")
                    except:
                        print(f"⚠️  Could not remove: {audio_file_path}")
        elif args.keep_audio and not args.keep_chunks:
            # Keep original audio but remove chunks
            for audio_file_path in audio_files_to_cleanup[1:]:  # Skip first (original)
                if os.path.exists(audio_file_path):
                    try:
                        os.remove(audio_file_path)
                    except:
                        pass

if __name__ == "__main__":
    main()

# Example usage:
# YouTube videos:
# python youtube-to-groq-whisper.py "https://www.youtube.com/watch?v=VIDEO_ID"
# python youtube-to-groq-whisper.py "https://www.youtube.com/watch?v=VIDEO_ID" --output "my_transcript.txt" --keep-audio
# python youtube-to-groq-whisper.py "https://www.youtube.com/watch?v=VIDEO_ID" --quality "32" --max-chunk-size 15
#
# Local video files:
# python youtube-to-groq-whisper.py --file "video.mp4"
# python youtube-to-groq-whisper.py --file "movie.avi" --output "movie_transcript.txt"
# python youtube-to-groq-whisper.py -f "presentation.mov" --keep-audio
#
# Local audio files:
# python youtube-to-groq-whisper.py --file "podcast.mp3"
# python youtube-to-groq-whisper.py --file "recording.wav" --model whisper-large-v3-turbo
# python youtube-to-groq-whisper.py -f "interview.m4a" --max-chunk-size 25
#
# With speaker diarization (using AssemblyAI):
# python youtube-to-groq-whisper.py "https://www.youtube.com/watch?v=VIDEO_ID" --speakers
# python youtube-to-groq-whisper.py --file "meeting.mp4" --speakers --output "meeting_with_speakers.txt"
# python youtube-to-groq-whisper.py -f "interview.mp3" --speakers --assemblyai-key "YOUR_KEY"
#
# With speaker identification (using AI to identify speaker names):
# python youtube-to-groq-whisper.py --file "meeting.mp4" --speakers
# python youtube-to-groq-whisper.py "https://www.youtube.com/watch?v=VIDEO_ID" --speakers --openrouter-key "YOUR_KEY"
#
# Identify speakers in existing transcript:
# python youtube-to-groq-whisper.py --identify-speakers-file "transcript.txt"
# python youtube-to-groq-whisper.py --identify-speakers-file "meeting_transcript.txt" --output "meeting_identified.txt"
#
# With inline timestamps (saves separate _timestamped.txt file):
# python youtube-to-groq-whisper.py --file "podcast.mp3" --timestamps
# python youtube-to-groq-whisper.py "https://www.youtube.com/watch?v=VIDEO_ID" --timestamps
# python youtube-to-groq-whisper.py --file "interview.mp4" --speakers --timestamps
# python youtube-to-groq-whisper.py --file "meeting.mp4" --speakers --timestamps --output "meeting.txt"