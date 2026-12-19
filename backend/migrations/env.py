"""Alembic берёт адрес базы из настроек приложения (или из -x url=... для тестовой базы)."""

from alembic import context
from sqlalchemy import create_engine

from app.config import settings
from app.models import Base

url = context.config.attributes.get("url") or context.get_x_argument(as_dictionary=True).get("url")

with create_engine(url or settings.database_url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, transactional_ddl=True)
    with context.begin_transaction():
        context.run_migrations()
