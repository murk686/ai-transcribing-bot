def generate_meeting_minutes(summary, topics):

    minutes = f"""
MEETING MINUTES

Key Summary
{summary}

Main Topics
"""

    for topic in topics:
        minutes += f"- {topic}\n"

    minutes += """

Action Items
- Review discussion points
- Follow up on key decisions
"""

    return minutes