import os
from fastapi import APIRouter, HTTPException
from typing import List, Dict

router = APIRouter(prefix="/fs", tags=["filesystem"])

@router.get("/ls")
async def list_directories(path: str = "/"):
    """List subdirectories of a given path for the browser UI."""
    if not os.path.isabs(path):
        path = os.path.expanduser("~") # Default to home if relative or empty
    
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Path not found")
    
    try:
        dirs = []
        # We only care about directories for the folder picker
        for item in os.listdir(path):
            full_path = os.path.join(path, item)
            if os.path.isdir(full_path):
                # Skip hidden folders except .git if we want? No, stick to visible
                if not item.startswith('.'):
                    dirs.append(item)
        
        dirs.sort(key=str.lower)
        
        return {
            "current_path": os.path.abspath(path),
            "parent_path": os.path.dirname(os.path.abspath(path)),
            "directories": dirs
        }
    except PermissionError:
        raise HTTPException(status_code=403, detail="Permission denied")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/home")
async def get_home():
    """Return the user's home directory path."""
    return {"home": os.path.expanduser("~")}
