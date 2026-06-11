"""Seed test users for a hosted (VPS) instance.

Standalone companion to seed_db.py — run AFTER it (roles must exist):

    python seed_db.py
    python seed_test_users.py

Idempotent: existing emails are kept as-is (on_conflict_do_nothing), the
user→role association is only added when missing. Uses the backend's own
hash_password so stored hashes are verifiable by the login service.
Dataset lives in data/test_users.py.
"""

import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.features.auth.models.role import Role as RoleDB
from src.features.auth.models.user import User as UserDB
from src.features.auth.models.user_roles import UserRoles as UserRolesDB
from src.features.auth.security.password import hash_password
from src.infra.db.session import SessionLocal
from data.test_users import TEST_USERS, TEST_USERS_PASSWORD


async def fetch_roles_by_name(session: AsyncSession) -> dict:
    result = await session.execute(select(RoleDB))
    return {role.name: role.id for role in result.scalars().all()}


async def get_or_create_user(session: AsyncSession, spec: dict, password_hash: str):
    result = await session.execute(
        pg_insert(UserDB)
        .values(
            id=uuid.uuid4(),
            first_name=spec["first_name"],
            last_name=spec["last_name"],
            email=spec["email"],
            password_hash=password_hash,
            is_active=spec.get("is_active", True),
        )
        .on_conflict_do_nothing()
        .returning(UserDB.id)
    )
    user_id = result.scalar_one_or_none()

    if user_id is None:  # already existed
        result = await session.execute(
            select(UserDB.id).where(UserDB.email == spec["email"])
        )
        user_id = result.scalar_one()
        return user_id, False
    return user_id, True


async def ensure_user_role(session: AsyncSession, user_id, role_id):
    await session.execute(
        pg_insert(UserRolesDB)
        .values(id=uuid.uuid4(), user_id=user_id, role_id=role_id)
        .on_conflict_do_nothing()
    )


async def run(session: AsyncSession):
    roles = await fetch_roles_by_name(session)
    if not roles:
        raise Exception("No roles found — run seed_db.py first")

    # One hash for the shared test password (bcrypt is slow; reuse is fine here)
    password_hash = hash_password(TEST_USERS_PASSWORD)

    created, skipped = 0, 0
    for spec in TEST_USERS:
        role_id = roles.get(spec["role"])
        if role_id is None:
            raise Exception(f"Unknown role {spec['role']!r} for {spec['email']}")

        user_id, was_created = await get_or_create_user(session, spec, password_hash)
        await ensure_user_role(session, user_id, role_id)

        created += int(was_created)
        skipped += int(not was_created)
        status = "created" if was_created else "exists "
        print(f"  [{status}] {spec['email']:<28} {spec['role']}")

    print(f"\nDone: {created} created, {skipped} already existed.")
    print(f"Password for all test users: {TEST_USERS_PASSWORD!r}")


async def main():
    print("Seeding test users ......")
    async with SessionLocal() as session:
        try:
            await run(session)
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


if __name__ == "__main__":
    asyncio.run(main())
