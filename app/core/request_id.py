import time
import uuid


def generate_request_id(service_code: str = "PRG") -> str:
    timestamp = int(time.time())
    short_id = uuid.uuid4().hex[:6]
    return f"{service_code}-{timestamp}-{short_id}"


def resolve_request_id(
    incoming: str | None,
    service_code: str = "PRG",
) -> str:
    if incoming and incoming.strip():
        return incoming.strip()
    return generate_request_id(service_code)