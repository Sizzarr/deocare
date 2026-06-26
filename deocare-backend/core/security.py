from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import warnings as _warnings
from core.config import JWT_SECRET, JWT_ALGORITHM, logger

security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        with _warnings.catch_warnings():
            _warnings.simplefilter("ignore")
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except Exception as e:
        logger.error(f"[VERIFY] FAILED: {type(e).__name__}: {e}")
        raise HTTPException(status_code=401, detail=f"Token error: {type(e).__name__}")
