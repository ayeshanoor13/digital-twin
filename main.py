from avatar import show_avatar
from brain import TwinBrain
from voice import TwinVoice


def main():
    brain = TwinBrain()
    voice = TwinVoice(whisper_size="base.en")
    tts_enabled = True

    print("Digital Twin ready.")
    print("Commands: '/v' speak (5s) | '/tts' toggle voice | '/voices' list voices | '/reset' clear memory | 'exit' quit.\n")
    show_avatar("IDLE")

    try:
        while True:
            user_text = input("\nYou (or /v): ").strip()
            if not user_text:
                continue
            if user_text.lower() in {"exit", "quit"}:
                break
            if user_text.lower() == "/reset":
                brain.reset_memory()
                show_avatar("IDLE", "Conversation memory cleared")
                continue
            if user_text.lower() == "/tts":
                tts_enabled = not tts_enabled
                status = "ON" if tts_enabled else "OFF"
                show_avatar("IDLE", f"Voice output {status}")
                continue
            if user_text.lower() == "/voices":
                voice.list_voices()
                idx = input("Select voice index: ").strip()
                if idx.isdigit():
                    voice.set_voice(int(idx))
                continue
            if user_text.lower() == "/v":
                show_avatar("LISTENING", "Listening for 5 seconds — speak now!")
                user_text = voice.listen(seconds=5)
                if not user_text:
                    show_avatar("IDLE", "Didn't catch anything — try /v again")
                    continue
                print(f"Heard: {user_text}")

            try:
                show_avatar("THINKING", "Thinking...")
                reply = brain.think(user_text)
                print(f"\nTwin: {reply}\n")
                if tts_enabled:
                    show_avatar("SPEAKING", "Speaking response...")
                    voice.speak(reply)
                show_avatar("IDLE")
            except Exception as e:
                show_avatar("IDLE", f"Error: {e}")
    finally:
        brain.close()


if __name__ == "__main__":
    main()
