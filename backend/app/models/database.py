from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()

class DiagnosisRecord(Base):
    __tablename__ = "diagnosis_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    image_path = Column(String(500))
    temperature = Column(Float)
    humidity = Column(Float)
    weather_condition = Column(String(50))
    detected_stress_type = Column(String(100))
    severity_percentage = Column(Float)
    created_at = Column(DateTime, default=datetime.now)

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "plant_diagnosis")

DATABASE_URL = f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
engine = create_engine(DATABASE_URL.replace("+aiomysql", ""))
SessionLocal = sessionmaker(bind=engine)

async def save_diagnosis_record(data):
    session = SessionLocal()
    record = DiagnosisRecord(
        detected_stress_type=data.get("stress_type"),
        severity_percentage=data.get("severity_percentage"),
        temperature=data.get("temperature"),
        humidity=data.get("humidity"),
        weather_condition=data.get("weather_condition")
    )
    session.add(record)
    session.commit()
    record_id = record.id
    session.close()
    return record_id

async def get_all_records():
    session = SessionLocal()
    records = session.query(DiagnosisRecord).all()
    session.close()
    return [{"id": r.id, "detected_stress_type": r.detected_stress_type,
             "severity_percentage": r.severity_percentage, "created_at": str(r.created_at)}
            for r in records]
