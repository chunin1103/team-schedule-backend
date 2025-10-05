# main.py
import os
import uuid
import google.generativeai as genai
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import crud, models, database

# Configure Gemini API
genai.configure(api_key=os.getenv("API_KEY"))

app = FastAPI()

# --- Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Lifespan Events ---
@app.on_event("startup")
async def startup():
    app.state.pool = await database.get_db_pool()

@app.on_event("shutdown")
async def shutdown():
    await app.state.pool.close()


# --- API Endpoints ---
@app.get("/api/users", response_model=List[models.User])
async def read_users(pool = Depends(lambda: app.state.pool)):
    return await crud.get_all_users_with_schedules(pool)

@app.put("/api/users/{user_id}", response_model=models.User)
async def update_user(user_id: uuid.UUID, user_update: models.UserUpdate, pool = Depends(lambda: app.state.pool)):
    updated_user = await crud.update_user_details(pool, user_id, user_update)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    # This response won't contain the user's schedule.
    # A design choice would be to fetch the schedule again here if needed.
    return updated_user

@app.post("/api/users/{user_id}/slots", status_code=status.HTTP_201_CREATED)
async def create_free_slots(user_id: uuid.UUID, slots: List[models.FreeSlot], pool = Depends(lambda: app.state.pool)):
    try:
        await crud.add_free_slots(pool, user_id, slots)
        return {"message": "Free slots added successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/users/{user_id}/slots", status_code=status.HTTP_200_OK)
async def delete_free_slots(user_id: uuid.UUID, slots: List[models.FreeSlot], pool = Depends(lambda: app.state.pool)):
    try:
        await crud.remove_free_slots(pool, user_id, slots)
        return {"message": "Free slots removed successfully"}
    except Exception as e:
        # A more specific error would be checking if the user exists first
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/users/{user_id}/regenerate-avatar", response_model=models.User)
async def regenerate_avatar(user_id: uuid.UUID, pool = Depends(lambda: app.state.pool)):
    # ... (existing code)
    raise HTTPException(status_code=501, detail="Not implemented yet")

