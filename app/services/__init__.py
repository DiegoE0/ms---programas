from app.services.programa_service import ProgramaService
from app.services.asignatura_service import AsignaturaService
from app.services.prerequisito_service import PrerequistoService
from app.services.malla_service import MallaService
from app.services.auditoria_client import registrar_log

__all__ = [
    "ProgramaService",
    "AsignaturaService",
    "PrerequistoService",
    "MallaService",
    "registrar_log",
]