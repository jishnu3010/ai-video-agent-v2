"""
AI Video Agent - Main Entry Point
Converts text/PDF context into a narrated animated video.
"""

import argparse
import os
from dotenv import load_dotenv
load_dotenv()

from agents.script_agent import ScriptAgent
from agents.audio_agent import AudioAgent
from agents.video_agent import VideoAgent
from utils.document_loader import load_context


def main():
    parser = argparse.ArgumentParser(description="AI Video Agent - Generate video from context")
    parser.add_argument("--text", type=str, help="Text context to generate video from")
    parser.add_argument("--pdf", type=str, help="Path to PDF file")
    parser.add_argument("--topic", type=str, default="the provided content", help="Topic title for the video")
    parser.add_argument("--output", type=str, default="output/final_video.mp4", help="Output video path")
    parser.add_argument("--voice-id", type=str, default="21m00Tcm4TlvDq8ikWAM", help="ElevenLabs voice ID")
    args = parser.parse_args()

    # --- Load context ---
    if args.pdf:
        print(f"📄 Loading PDF: {args.pdf}")
        context = load_context(pdf_path=args.pdf)
    elif args.text:
        print("📝 Using text context...")
        context = args.text
    else:
        print("❌ Please provide --text or --pdf")
        return

    os.makedirs("output", exist_ok=True)

    # --- Agent 1: Generate Script ---
    print("\n🤖 Agent 1: Generating video script with Claude...")
    script_agent = ScriptAgent()
    script = script_agent.generate(context, topic=args.topic)
    print(f"✅ Script ready: {len(script['scenes'])} scenes")

    # --- Agent 2: Generate Audio ---
    print("\n🎙️ Agent 2: Generating voiceover with ElevenLabs...")
    audio_agent = AudioAgent(voice="adam")
    audio_files = audio_agent.generate(script["scenes"])

    # Filter out failed scenes (None audio files)
    valid_scenes = []
    valid_audio = []
    for scene, audio in zip(script["scenes"], audio_files):
        if audio and os.path.exists(audio):
            valid_scenes.append(scene)
            valid_audio.append(audio)
        else:
            print(f"   ⚠️  Skipping scene {scene['id']} — no audio generated")

    if not valid_audio:
        print("❌ No audio generated. Check your ELEVENLABS_API_KEY and voice ID.")
        return

    print(f"✅ Audio ready: {len(valid_audio)}/{len(audio_files)} clips")

    # --- Agent 3: Generate Video ---
    print("\n🎬 Agent 3: Composing animated video...")
    video_agent = VideoAgent()
    video_agent.compose(valid_scenes, valid_audio, output_path=args.output)
    print(f"\n✅ Video saved to: {args.output}")


if __name__ == "__main__":
    main()