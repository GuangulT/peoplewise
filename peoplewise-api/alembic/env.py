import sys
import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import configuration and models
from core.config import settings
from db.base import Base

# Import all models to ensure they are registered with Base.metadata
from models.user import Role, Tenant
from models.fastapi_user import FastAPIUser
from models.department import Department, Job
from models.employee import Employee
from models.document import Document
from models.leave import LeaveType, LeavePolicy, EmployeeLeaveBalance, LeaveRequest
from models.payroll import Salary, CompensationReview, Bonus
from models.recruitment import JobOpening, JobRequirement
from models.location import Region, Country, Location
from models.performance import (
    PayGrade, Objective, SelfAssessment, ManagerReview,
    PerformanceScore, SkillGap, SentimentAnalysis, CandidateRanking
)
from models.audit import AuditLog, EmployeeMedia

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Set the database URL from our configuration
if settings.DATABASE_URL:
    # Replace asyncpg with psycopg2 for sync Alembic operations
    sync_url = settings.DATABASE_URL.replace('postgresql+asyncpg://', 'postgresql+psycopg2://')
    # Replace % with %% to escape interpolation in ConfigParser
    escaped_url = sync_url.replace('%', '%%')
    config.set_main_option("sqlalchemy.url", escaped_url)

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url") or settings.DATABASE_URL.replace('postgresql+asyncpg://', 'postgresql+psycopg2://').replace('%', '%%')
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    configuration = config.get_section(config.config_ini_section, {})
    
    # If no URL in config, use our settings
    if not configuration.get('sqlalchemy.url'):
        sync_url = settings.DATABASE_URL.replace('postgresql+asyncpg://', 'postgresql+psycopg2://')
        configuration['sqlalchemy.url'] = sync_url.replace('%', '%%')
    
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, 
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()