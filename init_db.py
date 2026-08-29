import asyncio
from app.database import engine, Base
from app.models import VendorYard, InsurancePartner, LogisticsPartner


async def init_models():
    async with engine.begin() as conn:
        # Drops tables if they exist (optional, for clean state)
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully!")


if __name__ == "__main__":
    asyncio.run(init_models())