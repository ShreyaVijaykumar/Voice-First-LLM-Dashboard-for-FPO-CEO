from fastapi import APIRouter, UploadFile, File
from app.services.asr_service import transcribe_and_translate
from app.services.intent_service import extract_intent

router = APIRouter(prefix="/voice", tags=["Voice"])

@router.post("/process")
async def process_voice(file: UploadFile = File(...)):
    audio_bytes = await file.read()

    transcription = transcribe_and_translate(audio_bytes)
    intent = extract_intent(transcription["english_text"])

    return {
        "hindi_text": transcription["hindi_text"],
        "english_text": transcription["english_text"],
        "intent": intent
    }
