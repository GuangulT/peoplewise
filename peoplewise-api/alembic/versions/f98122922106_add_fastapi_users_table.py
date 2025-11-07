"""Add FastAPI Users table

Revision ID: f98122922106
Revises: cae5135999a8
Create Date: 2025-07-05 04:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
import uuid

# revision identifiers, used by Alembic.
revision = 'f98122922106'
down_revision = 'cae5135999a8'
branch_labels = None
depends_on = None


def upgrade():
    # Create fastapi_users table
    op.create_table(
        'fastapi_users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('email', sa.String(320), nullable=False),
        sa.Column('hashed_password', sa.String(1024), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, default=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False, default=False),
        sa.Column('role_id', sa.Integer(), nullable=True),
        sa.Column('employee_id', sa.Integer(), nullable=True),
        sa.Column('phone', sa.String(20), nullable=True),
        sa.Column('department_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['role_id'], ['role.role_id']),
        sa.ForeignKeyConstraint(['employee_id'], ['employee.employee_id']),
        sa.ForeignKeyConstraint(['department_id'], ['department.department_id']),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('employee_id')
    )
    
    # Add indexes
    op.create_index('ix_fastapi_users_email', 'fastapi_users', ['email'])


def downgrade():
    # Drop indexes
    op.drop_index('ix_fastapi_users_email', 'fastapi_users')
    
    # Drop table
    op.drop_table('fastapi_users')