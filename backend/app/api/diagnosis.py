from fastapi import APIRouter, HTTPException
from app.schemas.diagnosis import DiagnosisRequest, DiagnosisResponse
from app.core.ai_engine import AIEngine
from app.models.database import save_diagnosis_record

router = APIRouter()
ai_engine = AIEngine()

@router.post("/diagnose", response_model=DiagnosisResponse)
async def diagnose(request: DiagnosisRequest):
    result = await ai_engine.process(request.image_base64, request.environment)
    record_id = await save_diagnosis_record(result)
    return DiagnosisResponse(code=200, message="success", data={**result, "record_id": record_id})

@router.get("/history")
async def get_history():
    from app.models.database import get_all_records
    records = await get_all_records()
    return {"code": 200, "data": records}
