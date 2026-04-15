# 🎙️ AI Transcribing Bot

A powerful AI-powered application that transcribes voice meetings, generates professional summaries, extracts key topics, and produces medico-legal style reports.

Built with **Whisper (medium.en)** for high-accuracy transcription and Streamlit for the user interface.

---

## ✨ Features

- **Accurate Transcription** — Uses OpenAI Whisper `medium.en` model
- **Smart Cleaning** — Automatically removes dictation commands and fixes common medical-legal terms
- **Summary Generation** — Creates professional medico-legal style summaries
- **Topic Extraction** — Identifies key topics using KeyBERT
- **Structured Insights** — Generates conclusions and recommendations
- **Report Export** — Download full report as text (PDF support ready)
- **Chat with Transcript** — Ask questions about the meeting content

---

## 📁 Project Structure
ai-transcribing-bot/
├── backend/
│   ├── transcriber.py          # Whisper transcription + cleaning
│   ├── summarizer.py           # Summary generation
│   ├── meeting_insights.py     # Structured insights
│   ├── topics.py               # Key topic extraction
│   ├── qa.py                   # Chat functionality
│   ├── pdf_export.py           # Report generation
│   └── main.py                 # Streamlit UI
├── models/                     # Whisper model (medium.en.pt)
├── uploads/                    # Temporary audio storage
├── venv/                       # Virtual environment
├── requirements.txt
└── README.md

## 📋 Requirements

Python 3.9+
FFmpeg (for audio processing)
Whisper medium.en model (auto-downloaded)

## Key Dependencies:

openai-whisper
streamlit
transformers
keybert
sentence-transformers
fpdf (optional)

## 🎯 How to Use

Upload an audio file (.mp3, .wav, or .m4a)
Click "🚀 Process Audio"
View:
Cleaned Transcript
Professional Summary
Key Topics
AI Insights

Download the full report