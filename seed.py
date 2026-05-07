import asyncio
import random
from database import async_session, engine, Base
from models import Whale, Transaction

# 独立舱室 1：只负责安全建表，建完立刻关闭通道释放锁
async def setup_db():
    print("🛠️ [Phase 0] 独立任务：浇筑数据表物理结构...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ 物理地基浇筑完毕，通道已释放！")

# 独立舱室 2：纯粹的数据注入洪流
async def seed_data():
    print("🌊 [Phase 1] 正在生成上古巨鲸...")
    async with async_session() as db:
        # 换一个绝对干净的终极 ID
        giant_whale = Whale(address="0x_LEVIATHAN_FINAL", balance="99999.99")
        db.add(giant_whale)
        await db.commit() 
        await db.refresh(giant_whale) 
        
        print(f"⚓ 巨鲸生成完毕！物理 ID: {giant_whale.id}")
        print("⏳ [Phase 2] 正在向数据库注入 500 条交易流水...")

        txs = []
        for _ in range(500):
            tx = Transaction(amount=round(random.uniform(0.1, 100.0), 2), whale_id=giant_whale.id)
            txs.append(tx)

        db.add_all(txs)
        await db.commit()
        print("✅ 物理注入完成！500 滴水已经填满金库蓄水池。")

# 主控引擎：按极其严格的顺序执行
async def main():
    await setup_db()
    await seed_data()

if __name__ == "__main__":
    asyncio.run(main())