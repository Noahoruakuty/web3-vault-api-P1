import asyncio
import json
import asyncpg
import redis.asyncio as redis # 使用 Redis 的异步版本

async def consume_data():
    print("🚀 消费者引擎启动：正在对接 Redis 缓冲池与 Postgres 金库...")
    
    # 1. 连接底层金库 (创建连接池，适合高频写入)
    dsn = "postgresql://lambda_admin:supersecret@localhost:5432/eth_whales"
    pg_pool = await asyncpg.create_pool(dsn)
    
    # 2. 连接内存缓冲池
    r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    
    print("✅ 物理管道对接完毕！开始抽水...")
    
    try:
        while True:
            # 3. 核心物理动作：阻塞式抽取 (BRPOP)
            # 它会死死盯着 "whale_alert_queue"，如果没有数据就一直等（不消耗任何 CPU）
            # 一旦探针塞进来一条数据，它会瞬间将其抽出！
            result = await r.brpop("whale_alert_queue", timeout=0)
            
            if result:
                queue_name, data_str = result
                tx_data = json.loads(data_str)
                
                # 4. 高压注入金库
                # ON CONFLICT DO NOTHING 是防止探针抓到重复数据导致金库崩溃的物理防御机制！
                insert_query = """
                INSERT INTO whale_transactions (tx_hash, value_eth, from_addr, to_addr)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (tx_hash) DO NOTHING;
                """
                
                # 从连接池借用一根管道执行写入
                async with pg_pool.acquire() as conn:
                    await conn.execute(
                        insert_query,
                        tx_data['hash'],
                        tx_data['value_eth'],
                        tx_data['from'],
                        tx_data['to']
                    )
                    
                print(f"🏦 成功入库: {tx_data['value_eth']:.4f} ETH | Hash: {tx_data['hash'][:10]}...")
                
    except Exception as e:
        print(f"❌ 管道破裂: {e}")
    finally:
        await pg_pool.close()
        await r.close()

if __name__ == "__main__":
    asyncio.run(consume_data())