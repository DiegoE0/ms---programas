import asyncio
import httpx
from datetime import datetime, timezone

from app.core.config import get_settings

settings = get_settings()


async def _enviar_log(payload: dict) -> None:
    """Envío interno fire-and-forget hacia ms-auditoria."""
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            await client.post(
                f"{settings.AUDITORIA_SERVICE_URL}/api/v1/logs",
                json=payload,
            )
    except Exception:
        # Fire-and-forget: nunca bloquea ni propaga errores
        pass


def registrar_log(
    request_id: str,
    funcionalidad: str,
    metodo: str,
    codigo_respuesta: int,
    duracion_ms: int,
    usuario_id: int | None = None,
    detalle: str = "",
) -> None:
    """
    Dispara el envío del log de forma asíncrona sin bloquear.
    Se llama al final de cada endpoint.
    """
    payload = {
        "request_id":      request_id,
        "microservicio":   settings.SERVICE_NAME,
        "funcionalidad":   funcionalidad,
        "metodo":          metodo,
        "codigo_respuesta": codigo_respuesta,
        "duracion_ms":     duracion_ms,
        "usuario_id":      usuario_id,
        "detalle":         detalle,
        "timestamp":       datetime.now(timezone.utc).isoformat(),
    }
    # Crea una tarea asyncio sin await (fire-and-forget)
    try:
        loop = asyncio.get_event_loop()
        loop.create_task(_enviar_log(payload))
    except RuntimeError:
        pass