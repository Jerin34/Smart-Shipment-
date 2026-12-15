import asyncio
from getpass import getpass
from app.db.session import AsyncSessionLocal,engine
from app.models.user import User
from app.core.enums import UserRole 
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserRegister
from pydantic import ValidationError

async def create_admin():
    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip()
    password = input("Admin password: ")
    confirm_password = input("Confirm password: ")
    
    if password != confirm_password:
        print("Passwords do not match")
        return
    try:
        data  = UserRegister(
            name=name,
            email=email,
            password=password,
        )
    except  ValidationError:
        print("Invalid name,email or password")
        return 
    async with AsyncSessionLocal()as db:
        repository = UserRepository(db)
        existing_user = await repository.get_by_email(str(data.email))
        if existing_user:
            print("Email already exists")
            return 
        admin = User(
            name= data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            role=UserRole.ADMIN,
            is_active=True
        )
        try:
            await repository.create(admin)
            await db.commit()
            print("Admin created successfully")
            print(f"Admin Id: {admin.id}")
            print(f"Email : {admin.email}")
            print(f"Role : {admin.role.value}")
        except Exception:
            await db.rollback()
            raise
async def main():
    try:
        await create_admin()
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())
    