from config import OWNER_ID
from database import get_role, upsert_user

OWNER = "owner"
CONTRIBUTOR = "contributor"
USER = "user"

async def register_user(user):
    role = OWNER if OWNER_ID and user.id == OWNER_ID else None
    await upsert_user(user.id, user.full_name or "Unknown", user.username, role)
    return await get_role(user.id)

async def is_owner(user_id):
    return bool(OWNER_ID and user_id == OWNER_ID) or await get_role(user_id) == OWNER

async def can_upload(user_id):
    return await is_owner(user_id) or await get_role(user_id) == CONTRIBUTOR
