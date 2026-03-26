from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Dict

from ..database import get_session
from ..models import Setting
from .. import llm

router = APIRouter(prefix="/llm", tags=["llm"])

@router.get("/models")
async def list_models(provider: str = Query(default="together"), session: Session = Depends(get_session)):
    """Fetch available models from the selected provider."""
    # 0. Get API key (for Together, we need it to list models)
    statement = select(Setting).where(Setting.key == f"{provider}_api_key")
    setting = session.exec(statement).first()
    
    if not setting:
        raise HTTPException(status_code=400, detail=f"{provider} API Key not configured.")
    
    try:
        models = llm.list_models(setting.value, provider_name=provider)
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/providers")
async def list_providers():
    """List supported LLM providers."""
    return [
        {"id": "together", "name": "Together.ai", "icon": "🤝"},
    ]
