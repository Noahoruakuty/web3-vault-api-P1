import asyncio
import asyncpg

DATABASE_URL = "postgresql://lambda_admin:supersecret@localhost:5432/eth_whales"

async def setup_database():
    print("🚀 正在强行连接金库...")
    conn = await asyncpg.connect(DATABASE_URL)
    
    print("🏗️ 正在锻造 'whales' 数据表...")
    # 执行 SQL 创世指令
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS whales (
            id SERIAL PRIMARY KEY,
            address VARCHAR(255) UNIQUE NOT NULL,
            balance VARCHAR(50),
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    
    print("🐋 正在向金库注入一头测试巨鲸...")
    # 塞入一条真实的测试数据，它的地址是 '0xVITALIK'
    await conn.execute('''
        INSERT INTO whales (address, balance) 
        VALUES ('0xVITALIK', '10000 ETH')
        ON CONFLICT (address) DO NOTHING;
    ''')
    
    await conn.close()
    print("✅ 金库初始化完毕！引力通道安全断开。")

# 启动异步创世引擎
if __name__ == "__main__":
    asyncio.run(setup_database())