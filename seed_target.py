import asyncio
from database import async_session
from models import Whale

async def create_target():
    async with async_session() as db:
        # 创造一个余额为 0 的纯净收款账户
        target = Whale(address="0x_TARGET_RECEIVER", balance="0.00")
        db.add(target)
        await db.commit()
        print("🎯 靶心巨鲸生成完毕！地址: 0x_TARGET_RECEIVER")

if __name__ == "__main__":
    asyncio.run(create_target())