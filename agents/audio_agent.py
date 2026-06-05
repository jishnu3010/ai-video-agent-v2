import os, re, time, requests

MAX_CHARS = 2400
RETRY_ATTEMPTS = 3
RETRY_DELAY = 8
SCENE_DELAY = 3
CHUNK_DELAY = 2


def split_text_into_chunks(text, max_chars=MAX_CHARS):
    if len(text) <= max_chars:
        return [text]
    chunks, current = [], ""
    for sentence in re.split(r'(?<=[.!?])\s+', text.strip()):
        if len(sentence) > max_chars:
            if current:
                chunks.append(current.strip())
                current = ""
            words, word_chunk = sentence.split(), ""
            for word in words:
                if len(word_chunk) + len(word) + 1 > max_chars:
                    chunks.append(word_chunk.strip())
                    word_chunk = word
                else:
                    word_chunk += (" " if word_chunk else "") + word
            if word_chunk:
                current = word_chunk
        elif len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current.strip())
            current = sentence
        else:
            current += (" " if current else "") + sentence
    if current.strip():
        chunks.append(current.strip())
    return chunks


def merge_audio_files(chunk_paths, output_path):
    with open(output_path, "wb") as out:
        for path in chunk_paths:
            with open(path, "rb") as f:
                out.write(f.read())
    for path in chunk_paths:
        try:
            os.remove(path)
        except:
            pass


class AudioAgent:
    def __init__(self, voice="adam"):
        self.api_key = os.environ.get("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY not set.")
        self.base_url = "https://api.elevenlabs.io/v1"
        self.voice_id = self._get_voice(voice)
        print(f"   🎙️ Voice: {self.voice_id}")

    def _get_voice(self, name):
        """Always fetch live voice IDs from ElevenLabs — never hardcoded."""
        try:
            r = requests.get(f"{self.base_url}/voices",
                             headers={"xi-api-key": self.api_key}, timeout=10)
            voices = r.json().get("voices", [])
            for v in voices:
                if v["name"].lower() == name.lower():
                    return v["voice_id"]
            if voices:
                print(f"   ℹ️ '{name}' not found, using: {voices[0]['name']}")
                return voices[0]["voice_id"]
        except Exception as e:
            print(f"   ⚠️ Could not fetch voices: {e}")
        return "pNInz6obpgDQGcFmaJgB"  # adam fallback

    def generate(self, scenes):
        audio_files = []
        os.makedirs("output/audio", exist_ok=True)

        for scene in scenes:
            sid = scene["id"]
            output_path = f"output/audio/scene_{sid}.mp3"

            if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                print(f"   ✅ Scene {sid} audio already exists, skipping.")
                audio_files.append(output_path)
                continue

            print(f"   🔊 Generating audio for scene {sid}...")
            chunks = split_text_into_chunks(scene["narration"])
            if len(chunks) > 1:
                print(f"      ✂️  Split into {len(chunks)} chunks")

            chunk_paths, success = [], True
            for idx, chunk in enumerate(chunks):
                chunk_path = f"output/audio/scene_{sid}_chunk_{idx}.mp3"
                print(f"      🔹 Chunk {idx+1}/{len(chunks)} ({len(chunk)} chars)")
                if not self._tts_with_retry(chunk, chunk_path):
                    print(f"   ❌ Scene {sid} chunk {idx+1} failed. Skipping scene.")
                    success = False
                    break
                chunk_paths.append(chunk_path)
                if idx < len(chunks) - 1:
                    time.sleep(CHUNK_DELAY)

            if success and chunk_paths:
                if len(chunk_paths) == 1:
                    os.rename(chunk_paths[0], output_path)
                else:
                    print(f"      🔗 Merging {len(chunk_paths)} chunks...")
                    merge_audio_files(chunk_paths, output_path)
                print(f"   ✅ Scene {sid} audio saved.")
                audio_files.append(output_path)
            else:
                print(f"   ⚠️ Scene {sid} skipped due to API error.")
                audio_files.append(None)

            if scene != scenes[-1]:
                print(f"      ⏳ Waiting {SCENE_DELAY}s (rate limit)...")
                time.sleep(SCENE_DELAY)

        return audio_files

    def _tts_with_retry(self, text, output_path):
        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                if self._tts(text, output_path):
                    return True
            except Exception as e:
                print(f"      ⚠️ Attempt {attempt}/{RETRY_ATTEMPTS} failed: {e}")
                if attempt < RETRY_ATTEMPTS:
                    wait = RETRY_DELAY * attempt
                    print(f"      🔄 Retrying in {wait}s...")
                    time.sleep(wait)
        return False

    def _tts(self, text, output_path):
        r = requests.post(
            f"{self.base_url}/text-to-speech/{self.voice_id}",
            headers={"Accept": "audio/mpeg", "Content-Type": "application/json",
                     "xi-api-key": self.api_key},
            json={"text": text, "model_id": "eleven_turbo_v2_5",
                  "voice_settings": {"stability": 0.5, "similarity_boost": 0.75,
                                     "style": 0.2, "use_speaker_boost": True}},
            timeout=30
        )
        if r.status_code == 429: raise Exception("Rate limit (429)")
        if r.status_code == 401: raise Exception("Bad API key (401)")
        if r.status_code == 404: raise Exception(f"Voice not found (404) — ID: {self.voice_id}")
        if r.status_code != 200: raise Exception(f"API error {r.status_code}: {r.text[:200]}")
        open(output_path, "wb").write(r.content)
        return True

    def check_quota(self):
        try:
            data = requests.get(f"{self.base_url}/user",
                                headers={"xi-api-key": self.api_key},
                                timeout=10).json()
            sub = data.get("subscription", {})
            used, limit = sub.get("character_count", 0), sub.get("character_limit", 0)
            print(f"   📊 Quota: {used}/{limit} used | {limit - used} remaining")
            return limit - used
        except Exception as e:
            print(f"   ⚠️ Could not check quota: {e}")