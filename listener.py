import asyncio
import websockets
import json
import os
import aiohttp
import redis
from dotenv import load_dotenv

# 读取重力场参数
load_dotenv()
WSS_URL = os.getenv("ALCHEMY_WSS_URL")
HTTP_URL = os.getenv("ALCHEMY_HTTP_URL")

# 1. 🔌 初始化本地的 Redis 内存引擎
# 就像插上了一块超级电容器，默认挂载在 6379 端口
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

async def fetch_transaction_details(session, tx_hash):
    payload = {
        "jsonrpc": "2.0",
        "method": "eth_getTransactionByHash",
        "params": [tx_hash],
        "id": 1
    }
    try:
        async with session.post(HTTP_URL, json=payload) as response:
            res_data = await response.json()
            tx = res_data.get("result")
            
            if tx:
                value_hex = tx.get("value", "0x0")
                value_wei = int(value_hex, 16)
                value_eth = value_wei / (10**18)
                
                # 依然只捕获大于 0.01 ETH 的有价值交易
                if value_eth > 0.01:
                    from_addr = tx.get("from")
                    to_addr = tx.get("to")
                    
                    # 2. 📦 组装我们要保存的数据包裹
                    tx_record = {
                        "hash": tx_hash,
                        "value_eth": value_eth,
                        "from": from_addr,
                        "to": to_addr
                    }
                    
                    # 3. 🚀 架构师核心动作：将数据瞬间压入 Redis 的列表（队列）中
                    # lpush 意思是 Left Push，把这个包裹从左侧强行塞进名为 "whale_alert_queue" 的管子里
                    r.lpush("whale_alert_queue", json.dumps(tx_record))
                    
                    # 保持控制台的视觉冲击力
                    print(f"💰 捕获巨鲸: {value_eth:.4f} ETH | 已瞬间压入 Redis 缓冲池!")
                    
    except Exception as e:
        pass

async def listen_to_mempool():
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                print("🔌 正在尝试建立全双工通信通道...")
                async with websockets.connect(WSS_URL) as ws:
                    print("✅ 物理连接成功！已切入以太坊主网。")
                    
                    subscribe_msg = {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "eth_subscribe",
                        "params": ["newPendingTransactions"]
                    }
                    await ws.send(json.dumps(subscribe_msg))
                    
                    while True:
                        message = await ws.recv()
                        data = json.loads(message)
                        tx_hash = data.get("params", {}).get("result")
                        
                        if tx_hash and isinstance(tx_hash, str):
                            asyncio.create_task(fetch_transaction_details(session, tx_hash))
                            
            except websockets.exceptions.ConnectionClosed:
                print("⚠️ 警告：连接意外断开！")
            except Exception as e:
                print(f"❌ 系统发生未知错误: {e}")
            
            print("⏳ 触发自我修复机制，5秒后重新发起连接...")
            await asyncio.sleep(5)

if __name__ == "__main__":
    # 4. ⚡ 启动前，物理探针会先测试一下 Redis 电源是否接通
    try:
        r.ping()
        print("⚡ Redis 内存缓冲池已联通！")
    except Exception as e:
        print("❌ 致命错误：Redis 未启动！请先在终端运行 sudo service redis-server start")
        exit()
        
    print("🚀 V3 探针系统启动 (Redis 缓冲模式)...")
    asyncio.run(listen_to_mempool())