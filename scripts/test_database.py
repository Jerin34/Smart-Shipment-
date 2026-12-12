
import asyncio
from uuid import uuid4

from sqlalchemy import select
from pwdlib import PasswordHash

from app.db.session import AsyncSessionLocal, engine
from app.models import User
from app.core.enums import UserRole


async def test_database():
    password_hash = PasswordHash.recommended()

    email = f"test-{uuid4().hex}@example.com"

    async with AsyncSessionLocal() as session:

        # Create a user
        user = User(
            name="Test Customer",
            email=email,
            password_hash=password_hash.hash("TestPassword123!"),
            role=UserRole.CUSTOMER
        )

        session.add(user)

        await session.commit()

        print("User inserted successfully")
        print(f"User ID: {user.id}")

    # Retrieve using a separate session
    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(User).where(User.email == email)
        )

        saved_user = result.scalar_one()

        print("\nUser retrieved successfully")
        print(f"Name: {saved_user.name}")
        print(f"Email: {saved_user.email}")
        print(f"Role: {saved_user.role.value}")
        print(f"Active: {saved_user.is_active}")
        print(f"Created at: {saved_user.created_at}")

        # Remove temporary test data
        await session.delete(saved_user)
        await session.commit()

        print("\nTest user removed successfully")


async def main():
    try:
        await test_database()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
