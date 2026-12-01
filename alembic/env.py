from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# ---- our project: where the DB is and what the tables look like ----
from database import Base, DATABASE_URL
import models  # important! without this line Alembic doesn't "see" the tables

# Alembic's settings (read from alembic.ini)
config = context.config

# Give Alembic the DB address from .env (so the password is never in alembic.ini)
config.set_main_option("sqlalchemy.url", DATABASE_URL.replace("%", "%%"))

# Logging setup from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# "These are the tables that SHOULD exist" - Alembic compares this to the real DB
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Writes the SQL to the screen instead of running it (rarely used)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Connects to the DB and runs the migrations (this is what we use)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()