import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.main import app
from app.db.database import get_db
from app.models.base import Base

# ── Base de datos en memoria para pruebas ───────────────────────
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# ── Crear y destruir tablas por sesión de prueba ────────────────
@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# ── Sesión de DB para cada prueba ───────────────────────────────
@pytest_asyncio.fixture
async def db_session():
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


# ── Sobrescribir dependencia get_db con DB de prueba ────────────
@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


# ── Datos de prueba reutilizables ───────────────────────────────
@pytest.fixture
def programa_data():
    return {
        "codigo":             "ING-SIS",
        "nombre":             "Ingeniería de Sistemas",
        "descripcion":        "Programa de prueba",
        "duracion_semestres": 10,
        "total_creditos":     160,
        "estado":             "activo",
        "coordinador_id":     1,
    }


@pytest.fixture
def asignatura_data():
    return {
        "codigo":            "MAT-101",
        "nombre":            "Cálculo Diferencial",
        "descripcion":       "Límites y derivadas",
        "creditos":          4,
        "semestre_sugerido": 1,
        "programa_codigo":   "ING-SIS",
        "horas_semanales":   4,
        "tipo":              "teorica",
        "estado":            "activo",
    }