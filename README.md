# Research Audio Transcriber

Developer starter for locally processing long English/Twi research recordings. No paid API is required. This is an experimental pipeline, not a certified transcript or a finished product.

## Development setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m research_transcriber
```

Open the extracted project directory in VS Code and select `.venv/Scripts/python.exe` as the interpreter. Editable installation exposes local source changes immediately; there is no desktop installer. Use the same interpreter for every command. Model weights download on first use.

### First development run (CLI)

```powershell
.\.venv\Scripts\python.exe -m research_transcriber "audio\sample.mp3" --model small
```

Start with a short, consented test recording. For the entire recording use `--model medium` or `--model large-v3` and omit `--offset`. For the remaining segment beginning at minute 59, use `--offset 3540`. The same source and settings resume from the last saved five-minute checkpoint. Changing settings creates another output folder. Default CPU/int8; CUDA requires appropriate NVIDIA libraries.

### Optional experimental features

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev,speakers,twi]"
$env:HF_TOKEN = "YOUR_READ_TOKEN"
.\.venv\Scripts\python.exe -m research_transcriber "audio\sample.mp3" --model small --diarize --pitch --hybrid
```

Accept the [Community-1 model terms](https://huggingface.co/pyannote/speaker-diarization-community-1) and obtain a [Hugging Face read token](https://huggingface.co/settings/tokens). Do not commit tokens. Optional models and dependencies may require adjustments; validate one feature at a time. The `.env.example` is documentation only; set variables in the shell. Models, audio, transcripts, and output folders stay local.

## Source layout

| Module | Responsibility |
|---|---|
| `cli.py` | Headless development and batch execution |
| `gui.py` | Tkinter desktop interface |
| `pipeline.py` | Audio decoding, chunking, translation and checkpoints |
| `models.py` | Experimental Twi model adapters |
| `speakers.py` | Diarization, attribution and pitch heuristics |
| `storage.py` | Timestamps, checksums, CSV and atomic checkpoints |
| `exporter.py` | Word, TXT and JSON exports |
| `config.py` | Local paths and environment settings |

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Unit tests use synthetic data and do not download speech models. GitHub Actions runs them on Windows. End-to-end inference is not yet validated.

## Output and review

`output/<source>_<settings hash>/` contains `Transcript.docx`, `Transcript.txt`, `Transcript.json`, `review.csv`, and `checkpoint.json`. The transcript is an automatic draft. Review the CSV, preserve timestamps and save a separate copy before resuming; the GUI can export a reviewed CSV into Word. The app uses Whisper translation as its primary candidate. Standard Whisper does not officially support Twi; the optional Kasanoma and Nebula outputs are alternatives in the CSV, not automatically trusted translations. They run only on detected short segments. Human verification is essential. Diarization labels do not equal participant numbers; pitch-based perceived voice labels are uncertain and do not establish sex or gender identity. Overlap may be missed.

## Repository setup

Create an empty GitHub repository (private recommended for research). From this directory:

```powershell
git init
git add .
git commit -m "Initial modular transcription prototype"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

If the remote already has commits, clone it first and copy the source files into that clone instead of overwriting history. Review `git status` before committing. No real audio or transcript is included. `.gitignore` is a safeguard, not a guarantee: inspect staged files for sensitive information. No license has been selected; select one before public redistribution and respect model licenses.

## Model references

- https://github.com/SYSTRAN/faster-whisper
- https://huggingface.co/Kennethdot/kasanoma_whisper
- https://huggingface.co/adwumatech-ai/nebula-st-whisper-twi-en
- https://huggingface.co/pyannote/speaker-diarization-community-1

See `ROADMAP.md` for implementation priorities and known gaps.
