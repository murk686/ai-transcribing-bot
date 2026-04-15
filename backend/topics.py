import re
from keybert import KeyBERT
from functools import lru_cache

# ---------------- LOAD MODEL (CACHED) ----------------
@lru_cache(maxsize=1)
def load_kw_model():
    return KeyBERT(model="all-MiniLM-L6-v2")

kw_model = load_kw_model()

# ---------------- CLEAN TEXT FOR TOPICS ----------------
def clean_text_for_topics(text):
    if not text:
        return ""
    
    # Remove dictation noise
    text = re.sub(r'\b(please type|next line|new paragraph|full stop|next heading|bolder of the line|bold line|bullet point|forestaff)\b', '', text, flags=re.IGNORECASE)
    
    # Fix common misheard medical terms
    corrections = {
        "winter statement": "witness statement",
        "macross": "Macclesfield",
        "finton": "Finton",
        "wet pass": "whiplash",
        "survival spine": "cervical spine",
        "intimate pain": "intermittent pain",
        "pass medical history": "past medical history",
    }
    for wrong, correct in corrections.items():
        text = re.sub(rf"\b{wrong}\b", correct, text, flags=re.IGNORECASE)
    
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# ---------------- MAIN FUNCTION ----------------
def extract_topics(text):
    if not text or len(text.strip()) < 50:
        return ["Personal Injury", "Medical Report", "Road Traffic Accident"]

    cleaned = clean_text_for_topics(text)

    try:
        # Extract keywords with better settings for medical-legal content
        keywords = kw_model.extract_keywords(
            cleaned,
            keyphrase_ngram_range=(1, 3),   # Allow 1-3 word phrases
            stop_words="english",
            use_maxsum=True,                # Better diversity
            top_n=10
        )

        topics = []
        seen = set()

        for phrase, score in keywords:
            phrase = phrase.strip().title()
            
            # Filter out bad/low-quality phrases
            if len(phrase) < 4 or score < 0.3:
                continue
            if any(bad in phrase.lower() for bad in ["full stop", "bold", "next", "please"]):
                continue
            if phrase in seen:
                continue
                
            seen.add(phrase)
            topics.append(phrase)
            
            if len(topics) >= 6:   # Max 6 good topics
                break

        # Fallback topics if extraction is poor
        if len(topics) < 3:
            topics = ["Road Traffic Accident", "Whiplash Injury", "Cervical Spine", "Medico-Legal Report", "Prognosis"]

        return topics[:6]

    except Exception as e:
        # Safe fallback
        return ["Road Traffic Accident", "Personal Injury", "Medical Examination", "Whiplash Injury", "Prognosis"]


# Optional: Simple clustering (not necessary for now)
def cluster_topics(topics):
    return list(dict.fromkeys(topics))  # remove duplicates while preserving order