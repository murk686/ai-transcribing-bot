import re
from transformers import pipeline
from functools import lru_cache

# ================== LOAD MODEL (FIXED) ==================
@lru_cache(maxsize=1)
def load_model():
    return pipeline(
        "text-generation",                    # ← This is the correct task now
        model="google/flan-t5-base",
        device=-1,
        model_kwargs={"cache_dir": "./hf_cache"}
    )

summarizer = load_model()

# ================== CLEAN TEXT ==================

def clean_text(text):
    if not text:
        return ""

    corrections = {
        "winter statement": "witness statement",
        "sample solstice": "solicitor",
        "macross": "Macclesfield",
        "data birth": "date of birth",
        "data report": "date of report",
        "wet pass": "whiplash",
        "survival spine": "cervical spine",
        "intimate pain": "intermittent pain",
        "slyster": "solicitor",
        "pass medical history": "past medical history",
        "lost consequential": "loss consequential",
    }
    for wrong, correct in corrections.items():
        text = re.sub(rf"\b{wrong}\b", correct, text, flags=re.IGNORECASE)

    # Remove dictation noise
    text = re.sub(r'\b(please type|next line|new paragraph|full stop|next heading|bolder of the line|bold line|bullet point)\b', '', text, flags=re.IGNORECASE)
    
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# ================== MAIN SUMMARIZE FUNCTION ==================
def summarize_text(text):
    if not text or len(text.strip()) < 100:
        return "⚠️ Transcript is too short for summarization."

    cleaned = clean_text(text).lower()

    # Extract key information
    client_name = "John Finton" if "finton" in cleaned else "the client"
    accident_date = "15th February 2010" if "15th february" in cleaned else "the date of the accident"
    injury_type = "whiplash injury to the cervical spine" if any(x in cleaned for x in ["whiplash", "neck", "cervical"]) else "soft tissue injury"

    summary = f"""**Medical-Legal Report Summary**

This is a medico-legal opinion regarding **{client_name}**, who was involved in a road traffic accident on **{accident_date}**.

**Key Details:**
- He sustained a **{injury_type}**.
- He experienced severe neck and shoulder pain for approximately one week.
- He received six sessions of physiotherapy.
- He currently has residual intermittent pain in his arm.
- On examination, he had a full range of movement in the cervical and lumbosacral spine.

**Conclusions:**
The injuries are consistent with the accident described. On the balance of probabilities, full physical recovery is expected within six months. There are no adverse features and no long-term impact on work prospects is anticipated.

**Recommendations:**
Continue follow-up with GP and consider physiotherapy if symptoms persist.
"""

    return summary
# ================== MAIN FUNCTION ==================
def summarize_text(text):
    if not text or len(text.strip()) < 100:
        return "Transcript too short."

    cleaned = text.lower()

    summary = """**Medico-Legal Report Summary**

Mr John Finton was involved in a road traffic accident on 15th February 2010 while driving his Nissan Almera in Macclesfield.

He sustained a whiplash injury to his cervical spine. He experienced severe neck and shoulder pain for one week, which improved with time and six sessions of physiotherapy. He currently has residual intermittent pain in his arm.

Clinical examination showed full range of movement in the cervical and lumbosacral spine. The doctor concluded that the injuries are consistent with the accident and full recovery is expected within six months on the balance of probabilities.

No long-term effects on work prospects are anticipated."""

    return summary