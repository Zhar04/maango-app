"""Prompt templates for AI features."""


def writing_feedback_prompt(text: str, level: str, task_desc: str = None) -> str:
    task_context = f"\nTask: {task_desc}" if task_desc else ""
    return f"""You are an expert English language teacher evaluating a student's writing.

Student Level: {level}{task_context}

Student's Writing:
\"\"\"{text}\"\"\"

Evaluate and respond ONLY with a JSON object:
{{
  "overallScore": "X/10",
  "strengths": ["strength1", "strength2"],
  "improvements": ["area1", "area2"],
  "grammarErrors": [{{"error": "the error", "correction": "the fix", "explanation": "why"}}],
  "vocabularySuggestions": ["suggestion1"],
  "cefrEstimate": "A1/A2/B1/B2/C1/C2",
  "teacherTip": "One specific actionable tip"
}}

Be specific and calibrate to {level} level."""


def speaking_feedback_prompt(transcript: str, level: str, topic: str = None) -> str:
    topic_context = f"\nTopic: {topic}" if topic else ""
    return f"""You are an expert English speaking assessor.

Student Level: {level}{topic_context}

Transcript:
\"\"\"{transcript}\"\"\"

Respond ONLY with JSON:
{{
  "fluencyScore": "X/10",
  "pronunciationNotes": "brief note",
  "grammarAccuracy": "X/10",
  "vocabularyRange": "X/10",
  "coherence": "X/10",
  "strengths": ["strength1"],
  "improvements": ["area1"],
  "cefrEstimate": "A1/A2/B1/B2/C1/C2",
  "sampleBetterResponse": "improved sentence"
}}"""


def study_plan_prompt(level: str, scores: dict, percentage: int) -> str:
    score_summary = ", ".join(
        f"{section}: {data.get('score', 0)}/{data.get('total', 0)}"
        for section, data in scores.items()
    )
    return f"""You are an expert English tutor creating a personalized study plan.

Level: {level}
Overall: {percentage}%
Scores: {score_summary}

Respond ONLY with JSON:
{{
  "priorityFocus": "The #1 area to focus on",
  "weeklyPlan": {{"week1": "activities", "week2": "activities"}},
  "specificExercises": [{{"skill": "listening", "activity": "description", "frequency": "daily"}}],
  "freeResources": [{{"name": "Name", "type": "app/website", "url": "...", "why": "reason"}}],
  "milestones": [{{"timeframe": "1 week", "goal": "measurable goal"}}],
  "encouragement": "motivating message"
}}

Be specific. Only recommend real free resources."""
