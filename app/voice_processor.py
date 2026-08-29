# app/voice_processor.py
import os
import requests
import whisper

_model = whisper.load_model("base")


def transcribe_whatsapp_voice_note(audio_url: str) -> str:
    """
    Downloads audio file and returns transcribed text string.
    """
    temp_path = "temp_voice_note.ogg"
    try:
        res = requests.get(audio_url, timeout=15)
        res.raise_for_status()
        with open(temp_path, "wb") as f:
            f.write(res.content)

        result = _model.transcribe(temp_path, language="sw")
        return result.get("text", "").strip()
    except Exception as e:
        print(f"Voice note error: {e}")
        return ""
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)