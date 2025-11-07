#!/usr/bin/env python3
"""
Migrate existing users from user_account table to fastapi_users table
=====================================================================

This script migrates users from the legacy user_account table to the new
FastAPI Users authentication system.
"""

import asyncio
import uuid
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import bcrypt
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://team:^%TEamPass@localhost:5432/peoplewise_db")
SYNC_DATABASE_URL = DATABASE_URL.replace("+asyncpg", "")

# Password hashing context (supports both bcrypt and argon2)
pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")

# User mapping from README
USER_MAPPINGS = {
    "sarah.chen@peoplewise.ai": {"employee_id": 1, "role_id": 1, "password": "password123"},
    "michael.rodriguez@peoplewise.ai": {"employee_id": 2, "role_id": 1, "password": "password123"},
    "danielle.bailey@peoplewise.ai": {"employee_id": 49, "role_id": 2, "password": "password123"},  # thomas.richardson
    "jennifer.smith@peoplewise.ai": {"employee_id": 3, "role_id": 3, "password": "password123"},
    "amanda.garcia@peoplewise.ai": {"employee_id": 4, "role_id": 3, "password": "password123"},
    "mark.lewis@peoplewise.ai": {"employee_id": 5, "role_id": 4, "password": "password123"},
    "ashley.lee@peoplewise.ai": {"employee_id": 6, "role_id": 4, "password": "password123"},
    "kathleen.cox@peoplewise.ai": {"employee_id": 7, "role_id": 5, "password": "password123"},
    "michelle.gray@peoplewise.ai": {"employee_id": 8, "role_id": 6, "password": "password123"},
}

async def migrate_users():
    """Migrate users from user_account to fastapi_users table"""
    
    # Create async engine
    engine = create_async_engine(DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        try:
            print("Starting user migration...")
            
            # First, check if fastapi_users table exists
            result = await session.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'fastapi_users'
                );
            """))
            table_exists = result.scalar()
            
            if not table_exists:
                print("ERROR: fastapi_users table does not exist. Please run: alembic upgrade head")
                return False
            
            # Check current state
            result = await session.execute(text("SELECT COUNT(*) FROM fastapi_users"))
            existing_count = result.scalar()
            print(f"Current fastapi_users count: {existing_count}")
            
            # Migrate each user
            migrated = 0
            for email, info in USER_MAPPINGS.items():
                try:
                    # Check if user already exists
                    result = await session.execute(
                        text("SELECT id FROM fastapi_users WHERE email = :email"),
                        {"email": email}
                    )
                    existing = result.scalar()
                    
                    if existing:
                        print(f"User {email} already exists, skipping...")
                        continue
                    
                    # Hash the password using argon2
                    hashed_password = pwd_context.hash(info["password"])
                    
                    # Get employee info for department
                    emp_result = await session.execute(
                        text("SELECT department_id FROM employee WHERE employee_id = :emp_id"),
                        {"emp_id": info["employee_id"]}
                    )
                    dept_id = emp_result.scalar()
                    
                    # Insert new user
                    user_id = str(uuid.uuid4())
                    await session.execute(text("""
                        INSERT INTO fastapi_users 
                        (id, email, hashed_password, is_active, is_superuser, is_verified, 
                         role_id, employee_id, department_id)
                        VALUES 
                        (:id, :email, :password, :active, :superuser, :verified, 
                         :role_id, :employee_id, :dept_id)
                    """), {
                        "id": user_id,
                        "email": email,
                        "password": hashed_password,
                        "active": True,
                        "superuser": info["role_id"] == 1,  # Super Admin
                        "verified": True,
                        "role_id": info["role_id"],
                        "employee_id": info["employee_id"],
                        "dept_id": dept_id
                    })
                    
                    print(f"✓ Migrated user: {email} (role_id: {info['role_id']}, employee_id: {info['employee_id']})")
                    migrated += 1
                    
                except Exception as e:
                    print(f"✗ Error migrating user {email}: {str(e)}")
                    continue
            
            # Commit all changes
            await session.commit()
            
            # Verify migration
            result = await session.execute(text("SELECT COUNT(*) FROM fastapi_users"))
            final_count = result.scalar()
            print(f"\nMigration complete!")
            print(f"Migrated {migrated} users")
            print(f"Total users in fastapi_users: {final_count}")
            
            # List migrated users
            result = await session.execute(text("""
                SELECT email, role_id, employee_id 
                FROM fastapi_users 
                WHERE email IN :emails
            """), {"emails": tuple(USER_MAPPINGS.keys())})
            
            print("\nMigrated users:")
            for row in result:
                print(f"  - {row.email} (role: {row.role_id}, employee: {row.employee_id})")
            
            return True
            
        except Exception as e:
            print(f"Migration failed: {str(e)}")
            await session.rollback()
            return False
        finally:
            await engine.dispose()

async def verify_login(email: str, password: str):
    """Verify that a user can login"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        try:
            result = await session.execute(
                text("SELECT hashed_password FROM fastapi_users WHERE email = :email"),
                {"email": email}
            )
            hashed = result.scalar()
            
            if hashed and pwd_context.verify(password, hashed):
                print(f"✓ Login verification successful for {email}")
                return True
            else:
                print(f"✗ Login verification failed for {email}")
                return False
        finally:
            await engine.dispose()

async def main():
    """Main migration function"""
    print("PeopleWise User Migration Script")
    print("=" * 50)
    
    # Run migration
    success = await migrate_users()
    
    if success:
        print("\nVerifying logins...")
        # Test a few logins
        test_users = [
            ("sarah.chen@peoplewise.ai", "password123"),
            ("danielle.bailey@peoplewise.ai", "password123"),
        ]
        
        for email, password in test_users:
            await verify_login(email, password)
    
    print("\nMigration script completed!")

if __name__ == "__main__":
    asyncio.run(main())