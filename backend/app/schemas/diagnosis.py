from pydantic import BaseModel

class Environment(BaseModel):
    temperature: float
    humidity: float
    condition: str

class DiagnosisRequest(BaseModel):
    image_base64: str
    environment: Environment

class DiagnosisResponse(BaseModel):
    code: int
    message: str
    data: dict
