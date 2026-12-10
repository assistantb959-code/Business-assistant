import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.getenv("DATABASE_URL")
pool = None

async def get_db_pool():
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(DB_URL)
    return pool

async def get_tenant_db(business_slug: str):
    """
    CRITICAL: This function fetches data but STRICTLY enforces the tenant.
    """
    db_pool = await get_db_pool()
    async with db_pool.acquire() as conn:
        # 1. Find the business ID
        business = await conn.fetchrow("SELECT id, name, status FROM businesses WHERE slug = $1", business_slug)
        
        if not business:
            return None, "Business not found"
            
        if business["status"] != "active":
            return None, "AI Paused due to unpaid subscription"

        # 2. Set the Postgres RLS (Row Level Security) context
        await conn.execute(f"SET app.tenant_id = '{business['id']}'")
        
        return business, conn
