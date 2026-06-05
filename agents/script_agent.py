"""
Script Agent - Groq LLM generates a 10-scene 8-10 minute video script.
"""

import os
import json
from groq import Groq


class ScriptAgent:
    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not set.")
        self.client = Groq(api_key=api_key)

    def generate(self, context: str, topic: str = "the content") -> dict:

        # Step 1: Generate 10 narrations separately (more reliable)
        narration_prompt = f"""You are a YouTube scriptwriter. Write EXACTLY 10 narration blocks for a video about: {topic}

SOURCE MATERIAL:
{context[:5000]}

Write EXACTLY 10 narrations. Each narration must be 150-200 words.
Write like a fast-paced YouTuber. Short punchy sentences. Emotional. Urgent.

Format your response EXACTLY like this (no extra text, no markdown):

SCENE 1 HEADING: The Warning
SCENE 1 NARRATION: [150-200 word narration here]

SCENE 2 HEADING: ChatGPT - The King
SCENE 2 NARRATION: [150-200 word narration here]

SCENE 3 HEADING: Claude - The Genius
SCENE 3 NARRATION: [150-200 word narration here]

SCENE 4 HEADING: Gemini - Inside Google
SCENE 4 NARRATION: [150-200 word narration here]

SCENE 5 HEADING: Midjourney - Instant Art
SCENE 5 NARRATION: [150-200 word narration here]

SCENE 6 HEADING: GitHub Copilot
SCENE 6 NARRATION: [150-200 word narration here]

SCENE 7 HEADING: ElevenLabs - Your Voice
SCENE 7 NARRATION: [150-200 word narration here]

SCENE 8 HEADING: Runway ML - Shock Moment
SCENE 8 NARRATION: [150-200 word narration here]

SCENE 9 HEADING: Perplexity and Notion
SCENE 9 NARRATION: [150-200 word narration here]

SCENE 10 HEADING: Sora and The Future
SCENE 10 NARRATION: [150-200 word narration here]

IMPORTANT: Write ALL 10 scenes. Do not stop early. Do not skip any scene."""

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": narration_prompt}],
            temperature=0.7,
            max_tokens=8000
        )

        raw = response.choices[0].message.content.strip()

        # Step 2: Parse the plain text response into structured JSON
        scenes = self._parse_scenes(raw)

        # Step 3: If parsing got less than 8 scenes, fallback to JSON mode
        if len(scenes) < 8:
            print(f"   ⚠️ Only got {len(scenes)} scenes, retrying with JSON mode...")
            scenes = self._generate_json_fallback(context, topic)

        print(f"   📊 Generated {len(scenes)} scenes")
        for s in scenes:
            words = len(s.get("narration", "").split())
            secs = words // 2
            print(f"      Scene {s['id']}: {words} words (~{secs}s)")

        return {"title": topic, "scenes": scenes}

    def _parse_scenes(self, raw: str) -> list:
        """Parse plain text SCENE X HEADING / NARRATION format."""
        scenes = []
        lines = raw.split("\n")
        current_id = None
        current_heading = ""
        current_narration = []
        collecting = False

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect heading line
            if line.upper().startswith("SCENE") and "HEADING:" in line.upper():
                # Save previous scene
                if current_id and current_narration:
                    scenes.append({
                        "id": current_id,
                        "heading": current_heading,
                        "narration": " ".join(current_narration).strip(),
                        "visual_description": "Dynamic animated background matching topic",
                        "duration_hint": 60
                    })
                # Start new scene
                parts = line.split(":", 1)
                current_heading = parts[1].strip() if len(parts) > 1 else f"Scene {len(scenes)+1}"
                # Extract scene number
                try:
                    num_part = line.upper().split("SCENE")[1].split("HEADING")[0].strip()
                    current_id = int(num_part)
                except:
                    current_id = len(scenes) + 1
                current_narration = []
                collecting = False

            elif line.upper().startswith("SCENE") and "NARRATION:" in line.upper():
                parts = line.split(":", 1)
                if len(parts) > 1 and parts[1].strip():
                    current_narration = [parts[1].strip()]
                collecting = True

            elif collecting and current_id:
                # Skip next scene heading lines
                if line.upper().startswith("SCENE") and "HEADING:" in line.upper():
                    collecting = False
                else:
                    current_narration.append(line)

        # Save last scene
        if current_id and current_narration:
            scenes.append({
                "id": current_id,
                "heading": current_heading,
                "narration": " ".join(current_narration).strip(),
                "visual_description": "Dynamic animated background matching topic",
                "duration_hint": 60
            })

        return scenes

    def _generate_json_fallback(self, context: str, topic: str) -> list:
        """Fallback: strict JSON with 2 API calls of 5 scenes each."""
        all_scenes = []

        for batch in range(2):
            start = batch * 5 + 1
            end = start + 4

            prompt = f"""Write scenes {start} to {end} of a 10-scene YouTube video about: {topic}

Return ONLY this JSON array (no markdown):
[
  {{"id": {start}, "heading": "Short heading", "narration": "150+ word narration here...", "visual_description": "visuals", "duration_hint": 60}},
  {{"id": {start+1}, "heading": "Short heading", "narration": "150+ word narration here...", "visual_description": "visuals", "duration_hint": 60}},
  {{"id": {start+2}, "heading": "Short heading", "narration": "150+ word narration here...", "visual_description": "visuals", "duration_hint": 60}},
  {{"id": {start+3}, "heading": "Short heading", "narration": "150+ word narration here...", "visual_description": "visuals", "duration_hint": 60}},
  {{"id": {end}, "heading": "Short heading", "narration": "150+ word narration here...", "visual_description": "visuals", "duration_hint": 60}}
]

Context: {context[:2000]}
Each narration MUST be 150+ words. Return ONLY the JSON array."""

            r = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=4000
            )
            raw = r.choices[0].message.content.strip()
            if "```" in raw:
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            try:
                batch_scenes = json.loads(raw.strip())
                all_scenes.extend(batch_scenes)
            except Exception as e:
                print(f"   ⚠️ Batch {batch+1} JSON parse failed: {e}")

        return all_scenes