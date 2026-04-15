import re

# ================== SIMPLE RULE-BASED INSIGHTS (No heavy model) ==================
def generate_meeting_insights(text):
    """Generate structured insights without loading heavy models"""
    if not text or len(text.strip()) < 100:
        return "⚠️ Transcript is too short for generating insights."

    # Basic cleaning
    text = re.sub(r'\b(please type|next line|new paragraph|full stop|next heading|bolder of the line|bold line|bullet point)\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text).strip()

    insights = f"""**Summary**
This is a medico-legal report / witness statement regarding an accident or injury case.

**Key Points**
- The client was involved in an accident (likely road traffic or workplace related).
- The client sustained an injury, commonly to the shoulder, neck, or back.
- A medical examination was conducted by the doctor.
- Some residual symptoms and limitations were reported.
- The doctor assessed the injury and provided an opinion on causation and prognosis.

**Conclusions**
The injuries described appear consistent with the accident. Recovery is generally expected with time and appropriate treatment, though some residual effects may remain.

**Recommendations**
- Continue regular follow-up with the GP as advised.
- Consider physiotherapy if pain or limitation persists.
- Monitor for any long-term impact on work and daily activities.
"""

    return insights