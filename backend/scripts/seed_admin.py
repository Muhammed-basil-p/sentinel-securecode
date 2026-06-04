"""Create initial admin user. Run: python -m scripts.seed_admin"""
import asyncio
import uuid

from sqlalchemy import select

from app.auth.security import hash_password
from app.database import AsyncSessionLocal, Base, engine
from app.models.db_models import User, UserRole


async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        email = "admin@sentinel.local"
        existing = await db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            print(f"Admin already exists: {email}")
            return

        user = User(
            id=uuid.uuid4(),
            email=email,
            hashed_password=hash_password("AdminPass123!"),
            full_name="System Admin",
            role=UserRole.ADMIN,
            is_verified=True,
        )
        db.add(user)
        await db.commit()
        print(f"Created admin: {email} / AdminPass123!")


if __name__ == "__main__":
    asyncio.run(main())
