import os
from typing import Optional

from fastapi import Header, HTTPException, status


API_SECRET_TOKEN = os.getenv("BFB_API_TOKEN", "bfb-ai-secret-token-2026")


def verify_api_token(x_api_token: Optional[str] = Header(default=None)):
    """
    Mobil tətbiq və API sorğuları üçün token təhlükəsizliyi yoxlanışı.
    """
    if x_api_token != API_SECRET_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Etibarsız və ya çatışmayan API tokeni."
        )
    return True
