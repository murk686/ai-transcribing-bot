def create_pdf(transcript, summary, insights="", topics=None, filename="AI_Meeting_Report.txt"):
    """Creates a clean text report (more reliable than PDF for now)"""
    if topics is None:
        topics = []

    report = f"""==============================
   AI TRANSCRIBING REPORT
==============================

Language: en
------------------------------
TRANSCRIPT
------------------------------
{transcript}

------------------------------
SUMMARY
------------------------------
{summary}

------------------------------
TOPICS
------------------------------
{', '.join(topics) if topics else 'No topics extracted'}

------------------------------
INSIGHTS
------------------------------
{insights if insights else 'No insights generated'}

------------------------------
--- END OF REPORT ---
"""

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"✅ Report saved as {filename}")
        return filename
    except Exception as e:
        print(f"Error saving report: {e}")
        return None