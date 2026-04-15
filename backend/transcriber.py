import whisper
import re
import subprocess
import os
from functools import lru_cache

# =========================================================
# LOAD MODEL
# =========================================================
@lru_cache(maxsize=1)
def load_whisper(): 
    return whisper.load_model("medium.en", download_root="./models")

whisper_model = load_whisper()

# =========================================================
# AUDIO PREPROCESSING
# =========================================================
def convert_audio(input_path):
    output_path = input_path + "_clean.wav"
    command = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-ac", "1",
        "-ar", "16000",
        "-af", "highpass=80,volume=2.0",   # Stronger volume boost
        "-vn",
        output_path
    ]
    print(f"DEBUG: Running ffmpeg on {input_path}")
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_path


# =========================================================
# IMPROVED CLEANING FOR MEDICAL-LEGAL DICTATION
# =========================================================
def clean_medical_dictation(text):
    if not text:
        return "No transcript generated."

    # Remove dictation instructions aggressively
    text = re.sub(r'\b(put .* in bold|on the left hand side|solicitors ref in bold|it is ab slash|slash fgh slash|full stop|please type|next line|new paragraph|bold and aligned|boldening the line)\b', '', text, flags=re.IGNORECASE)

    # Convert some commands to formatting
    text = re.sub(r'\b(bolder of the line|bold line|next heading bolder)\b', '**', text, flags=re.IGNORECASE)
    text = re.sub(r'\b(bullet point these|new bullet point)\b', '\n- ', text, flags=re.IGNORECASE)

    # Medical-legal corrections
    corrections = {
        "winter statement": "witness statement",
        "sample solstice": "solicitor",
        "macross": "Macclesfield",
        "fintan": "Finton",
        "with less injury": "whiplash injury",
        "mother-liners": "",
        "forestaff": ".",
        "software": "off work",
        "survivor's spine": "cervical spine",
        "bullet pain": "full",
    }
    
    for wrong, correct in corrections.items():
        text = re.sub(rf"\b{wrong}\b", correct, text, flags=re.IGNORECASE)

    # Final cleanup
    text = re.sub(r"\[\d+.*?\]", "", text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\.\s*\.', '.', text)
    text = re.sub(r' ,', ',', text)

    return text.strip()
# =========================================================
# MAIN FUNCTION WITH DEBUG
# =========================================================
def transcribe_and_analyze(audio_path):
    print(f"\n=== DEBUG START: Processing {audio_path} ===")
    
    if not os.path.exists(audio_path):
        print("ERROR: Audio file not found!")
        return {"transcript": "❌ File not found", "insights": "", "language": "unknown"}

    print(f"File size: {os.path.getsize(audio_path) / (1024*1024):.2f} MB")

    # Convert audio
    clean_audio = convert_audio(audio_path)
    print(f"Clean audio created: {clean_audio}")

    # Transcribe
    print("Starting Whisper transcription... (this may take 30-90 seconds)")
    result = whisper_model.transcribe(
        clean_audio,
        language="en",
        fp16=False,
        temperature=0.0,
        initial_prompt="This is a doctor dictating a formal medico-legal report for a road traffic accident.",
        condition_on_previous_text=False
    )

    raw_text = result.get("text", "").strip()
    print(f"Raw transcript length: {len(raw_text)} characters")
    if raw_text:
        print("First 400 characters of RAW transcript:")
        print(raw_text[:400])
    else:
        print("WARNING: Whisper returned empty text!")

    cleaned_text = clean_medical_dictation(raw_text)
    
    print(f"Final cleaned transcript length: {len(cleaned_text)}")

    # Cleanup
    try:
        os.remove(clean_audio)
        print("Temporary file deleted")
    except:
        pass

    print("=== DEBUG END ===\n")

    return {
        "transcript": cleaned_text if cleaned_text else "Whisper returned empty or very poor transcription.",
        "insights": "Insights generation skipped in debug mode",
        "language": result.get("language", "en")
    }