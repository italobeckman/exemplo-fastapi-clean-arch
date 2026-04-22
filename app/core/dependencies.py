from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_factory

async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Injeção de dependência para obter uma sessão assíncrona do banco de dados.
    Esta sessão será repassada para os repositórios via injeção.
    """
    async with async_session_factory() as session:
        yield session
