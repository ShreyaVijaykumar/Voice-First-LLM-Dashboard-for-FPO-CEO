import whisper
import tempfile
import os

model = whisper.load_model("base")

def transcribe_and_translate(audio_bytes: bytes):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        f.write(audio_bytes)
        temp_audio_path = f.name

    try:
        result = model.transcribe(
            temp_audio_path,
            language="hi",
            task="translate"  # Hindi → English
        )

        return {
            "hindi_text": result.get("text_original", ""),
            "english_text": result["text"]
        }
    finally:
        os.remove(temp_audio_path)
