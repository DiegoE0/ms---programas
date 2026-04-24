from app.models.base import Base
from app.models.programa import Programa
from app.models.asignatura import Asignatura
from app.models.prerequisito import Prerequisito
from app.models.version_malla import VersionMalla
from app.models.config_creditos import ConfigCreditosSemestre

__all__ = [
    "Base",
    "Programa",
    "Asignatura",
    "Prerequisito",
    "VersionMalla",
    "ConfigCreditosSemestre",
]