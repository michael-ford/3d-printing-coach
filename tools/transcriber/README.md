# Bundled transcriber

`transcriber_tool.py` — CLI wrapper around Groq Whisper for transcribing YouTube videos and local audio/video files. Used by the `fusion360-tutor` skill's `add_video.sh` to build timestamped transcripts.

Originally written by Mike Ford for personal use; bundled here (with API keys removed) so installing this plugin gives you the full pipeline out of the box.

## Setup

### 1. Install dependencies

Pip / venv:
```bash
pip install -r "${CLAUDE_PLUGIN_ROOT}/tools/transcriber/requirements.txt"
brew install ffmpeg   # required for audio decoding
```

Or with uv (recommended):
```bash
uv pip install --system -r "${CLAUDE_PLUGIN_ROOT}/tools/transcriber/requirements.txt"
brew install ffmpeg
```

### 2. Get a Groq API key

Free tier is generous. Sign up: https://console.groq.com/keys

Set it in your shell:
```bash
export GROQ_API_KEY=gsk_your_key_here
```

Add that line to `~/.zshrc` or `~/.bashrc` to persist.

The transcriber also supports optional speaker diarization (AssemblyAI) and speaker identification (OpenRouter / Gemini). Set `ASSEMBLYAI_API_KEY` and `OPENROUTER_API_KEY` only if you want those features — `add_video.sh` does not use them.

### 3. Test it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/tools/transcriber/transcriber_tool.py" \
  "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  --timestamps --output /tmp/test.txt --no-review
```

## CLI surface (what `add_video.sh` relies on)

```
transcriber_tool.py <url_or_file>
  --file <path>          # transcribe a local file instead of a URL
  --timestamps           # emit "[MM:SS] text" lines (required by fusion360-tutor)
  --output <path>        # write transcript here (also writes <path>_timestamped.txt)
  --no-review            # skip interactive review prompts
  --api-key <key>        # override $GROQ_API_KEY
```

## Replacing it

If you already have a transcriber that emits `[MM:SS] text` lines (e.g. `whisper`, `whisperx`, OpenAI's `whisper` CLI), point the tutor at it:

```bash
export TRANSCRIBER_TOOL=/path/to/your/transcriber
```

`add_video.sh` calls it with the same `--file --timestamps --output --no-review` arguments documented above.
