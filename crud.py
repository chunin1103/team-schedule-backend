# crud.py
import asyncpg
import uuid
from typing import List, Dict
import models

# --- READ ---
async def get_all_users_with_schedules(pool: asyncpg.Pool) -> List[models.User]:
    users_query = "SELECT id, name, color, avatar_url FROM users ORDER BY created_at;"
    schedules_query = "SELECT user_id, slot_date, slot_time FROM free_slots;"

    async with pool.acquire() as conn:
        user_records = await conn.fetch(users_query)
        schedule_records = await conn.fetch(schedules_query)

    schedules_by_user: Dict[uuid.UUID, List] = {}
    for record in schedule_records:
        user_id = record['user_id']
        if user_id not in schedules_by_user:
            schedules_by_user[user_id] = []
        schedules_by_user[user_id].append({
            "slot_date": record['slot_date'],
            "slot_time": record['slot_time']
        })

    users_list = []
    for user_record in user_records:
        user_id = user_record['id']
        user_data = dict(user_record)
        user_data['schedule'] = schedules_by_user.get(user_id, [])
        users_list.append(models.User(**user_data))

    return users_list

# --- UPDATE ---
async def update_user_details(pool: asyncpg.Pool, user_id: uuid.UUID, user_update: models.UserUpdate) -> models.User:
    query = """
        UPDATE users SET name = $1, color = $2, updated_at = NOW()
        WHERE id = $3
        RETURNING id, name, color, avatar_url;
    """
    async with pool.acquire() as conn:
        user_record = await conn.fetchrow(query, user_update.name, user_update.color, user_id)
        if not user_record:
            return None # Or raise an exception
        # Note: This doesn't return the schedule. You might need another query if you want the full user object.
        return models.User(**dict(user_record))


# --- CREATE (for Free Slots) ---
async def add_free_slots(pool: asyncpg.Pool, user_id: uuid.UUID, slots: List[models.FreeSlot]):
    query = "INSERT INTO free_slots (user_id, slot_date, slot_time) VALUES ($1, $2, $3);"
    # Prepare data for batch insertion
    data_to_insert = [(user_id, slot.slot_date, slot.slot_time) for slot in slots]
    async with pool.acquire() as conn:
        # Use a transaction to ensure all slots are added or none are
        async with conn.transaction():
            await conn.executemany(query, data_to_insert)

# --- DELETE (for Free Slots) ---
async def remove_free_slots(pool: asyncpg.Pool, user_id: uuid.UUID, slots: List[models.FreeSlot]):
    query = "DELETE FROM free_slots WHERE user_id = $1 AND slot_date = $2 AND slot_time = $3;"
    # Prepare data for batch deletion
    data_to_delete = [(user_id, slot.slot_date, slot.slot_time) for slot in slots]
    async with pool.acquire() as conn:
        # Use a transaction to ensure all slots are removed or none are
        async with conn.transaction():
            await conn.executemany(query, data_to_delete)

# You would add other functions here:
# - create_user(pool, user_data)
# - delete_user(pool, user_id)
# - update_user_avatar(pool, user_id, new_avatar_url)

