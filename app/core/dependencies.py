from fastapi import Header, HTTPException, status, Depends
from typing import Optional
import httpx

from app.core.config import get_settings
from app.core.request_id import resolve_request_id
from app.core.security import decode_access_token

settings = get_settings()

# Tokens de aplicación conocidos (plain text esperado por servicio)
APP_TOKENS: dict[str, str] = {
    "ms-horarios":  "token_plain_horarios",   # reemplazar con valor real
    "ms-matriculas": "token_plain_matriculas", # reemplazar con valor real
}


# ─────────────────────────────────────────────
# Extrae y valida JWT del header Authorization
# ─────────────────────────────────────────────

async def get_current_user(
    authorization: str = Header(..., description="Bearer <JWT>"),
) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Use: Bearer <token>",
        )
    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = decode_access_token(token)
        return payload
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token JWT inválido o expirado",
        )


# ─────────────────────────────────────────────
# Valida sesión activa contra ms-autenticacion
# ─────────────────────────────────────────────

async def validate_session(
    current_user: dict = Depends(get_current_user),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
) -> dict:
    request_id = resolve_request_id(x_request_id)
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"{settings.AUTH_SERVICE_URL}/api/v1/sesiones/validar",
                headers={
                    "Authorization": f"Bearer {current_user.get('raw_token', '')}",
                    "X-Request-ID": request_id,
                },
            )
        if resp.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesión no activa o expirada",
            )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ms-autenticacion no disponible",
        )
    return current_user


# ─────────────────────────────────────────────
# Valida permiso específico contra ms-roles
# (Desactivado para pruebas locales sin microservicios)
# ─────────────────────────────────────────────

def require_permission(permission_code: str):
    async def _check(
        current_user: dict = Depends(get_current_user),
    ) -> dict:
        # MODO DESARROLLO: Solo valida JWT, sin ms-roles ni ms-autenticacion
        # Para habilitación de ms-roles y ms-autenticacion, cambiar a:
        # current_user: dict = Depends(validate_session),
        return current_user
    return _check


# ─────────────────────────────────────────────
# Valida token de aplicación AES-256 (S2S)
# ─────────────────────────────────────────────

async def verify_s2s_token(
    x_app_token: str = Header(..., alias="X-App-Token"),
    x_request_id: str = Header(..., alias="X-Request-ID"),
) -> str:
    from app.core.security import decrypt_app_token
    try:
        plain = decrypt_app_token(x_app_token)
        if plain not in APP_TOKENS.values():
            raise ValueError("Token no reconocido")
        return plain
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de aplicación inválido o inactivo",
        )