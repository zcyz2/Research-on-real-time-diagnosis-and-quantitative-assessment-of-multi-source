from fastapi import APIRouter, HTTPException
from app.schemas.diagnosis import DiagnosisRequest, DiagnosisResponse
from app.core.ai_engine import AIEngine
from app.models.database import save_diagnosis_record
import logging

router = APIRouter()
ai_engine = AIEngine()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@router.post("/diagnose", response_model=DiagnosisResponse)
async def diagnose(request: DiagnosisRequest):
    try:
        logger.info(f"收到诊断请求，图片大小: {len(request.image_base64)} 字节")
        result = await ai_engine.process(request.image_base64, request.environment)
        record_id = await save_diagnosis_record(result)
        logger.info("诊断成功")
        return DiagnosisResponse(code=200, message="success", data={**result, "record_id": record_id})
    except Exception as e:
        logger.error(f"诊断失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_history():
    from app.models.database import get_all_records
    records = await get_all_records()
    return {"code": 200, "data": records}
