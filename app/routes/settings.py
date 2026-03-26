import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel
from ..database import get_session
from ..models import Setting

router = APIRouter(prefix="/settings", tags=["settings"])

class KeyRequest(BaseModel):
    key: str

@router.get("/status")
async def get_settings_status(session: Session = Depends(get_session)):
    """Check if the Together.ai API key is configured."""
    statement = select(Setting).where(Setting.key == "together_api_key")
    setting = session.exec(statement).first()
    return {"configured": setting is not None}

@router.post("/verify")
async def verify_key(req: KeyRequest):
    """Verify a key by calling Together.ai's models list endpoint."""
    url = "https://api.together.xyz/v1/models"
    headers = {"Authorization": f"Bearer {req.key}"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return {"status": "valid"}
        else:
            raise HTTPException(status_code=401, detail="Invalid API key")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")

@router.post("/save")
async def save_key(req: KeyRequest, session: Session = Depends(get_session)):
    """Save the Together.ai API key to the database."""
    statement = select(Setting).where(Setting.key == "together_api_key")
    setting = session.exec(statement).first()

    if setting:
        setting.value = req.key
    else:
        setting = Setting(key="together_api_key", value=req.key)

    session.add(setting)
    session.commit()
    return {"status": "ok", "message": "API key saved"}
