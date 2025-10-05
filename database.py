# database.py
import os
import asyncpg
import ssl
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# We will create a connection pool when the app starts
db_pool = None

async def get_db_pool():
    global db_pool
    if db_pool is None:
        # Create an SSL context. This is often required for cloud databases.
        # It tells the connection to trust the server's certificate without
        # needing to verify it against a specific CA (Certificate Authority).
        ctx = ssl.create_default_context(cafile=None)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        db_pool = await asyncpg.create_pool(dsn=DATABASE_URL, ssl=ctx)
    return db_pool
