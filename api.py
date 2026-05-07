from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from schemas import TransferRequest
from fastapi import HTTPException


from sqlalchemy import select
from sqlalchemy.orm import selectinload # ⚡ 防止 N+1 爆炸的核心组件


# ⚡ 引入我们刚刚在工业区打造的新模块！
from database import get_db
from models import Whale , Transaction

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from auth import verify_password, create_access_token, get_current_user # 引入你这几天造的机器

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Web3 Whale API", description="ORM 驱动的巨鲸观测台")

# 🌍 跨域资源共享 (CORS) 装甲
app.add_middleware(
    CORSMiddleware,
    # 🛑 核心白名单：只有下面这些域名的前端页面，才有资格跟我们的 API 说话！
    allow_origins=[
        "http://localhost:3000",      # 你的 React/Vue 本地开发环境
        "https://my-web3-vault.com",  # 你未来的生产环境域名
    ],
    allow_credentials=True,
    allow_methods=["*"],              # 允许 GET, POST, PUT, DELETE 等所有动作
    allow_headers=["*"],              # 允许携带所有 Headers（包括我们的 JWT Authorization 头）
)


# ⚡ 初始化限制器：默认按客户端 IP 地址进行识别
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
# ⚡ 注册错误处理器：当有人刷得太快时，返回一个优雅的 429 错误
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    前台授权机：FastAPI 的 OAuth2PasswordRequestForm 会自动在 Swagger 里生成一个登录框。
    """
    # 1. 模拟数据库查询（为了今天测试顺畅，我们先假设数据库里只有 lambda_admin）
    # 这里的哈希值是你周一用 get_password_hash("123456") 算出来的乱码，请替换成你自己的！
    db_user_hash = "$2b$12$1JjGSvAq/f5uWthwH8fcpOQGWLTlG5Z9nIYjIwjoMiWjIpduRs.ye" 
    
    # 2. 物理校验：账号对不对？密码放进粉碎机后，和数据库里的乱码能不能对上？
    if form_data.username != "lambda_admin" or not verify_password(form_data.password, db_user_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. 校验通过，启动 JWT 签发机！
    access_token = create_access_token(data={"sub": form_data.username})
    
    # 4. 把通行证发给用户（必须按照这种格式返回，Swagger 才能认得出来）
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/vault/my-data")
def read_vault_data(current_user: str = Depends(get_current_user)):
    """
    绝密接口：大门上装了 Depends(get_current_user) 闸机。
    没有 Token，或者 Token 伪造/过期，都会被物理弹射！
    """
    return {
        "message": "Welcome to the Web3 Vault, Architect.",
        "user": current_user,
        "secret_balance": "1000 ETH"
    }



# 现在的 FastAPI 极其轻量化，所有的沉重数据库逻辑都被剥离到了 database.py 里

# === 路由模块 ===

@app.get("/api/whales")
async def get_latest_whales(limit: int = 10, db: AsyncSession = Depends(get_db)):
    """大范围雷达：获取最新巨鲸记录 (ORM 引擎驱动)"""
    # ⚡ 工业魔法 1：不需要写 SQL 字符串了！直接用 Python 语法生成查询
    query = select(Whale).limit(limit)
    
    # 执行查询
    result = await db.execute(query)
    # 提取所有的巨鲸 3D 晶体对象
    whales = result.scalars().all()
    
    # 将 Python 对象转化为前端能看懂的 JSON 字典
    return {
        "status": "success", 
        "data": [{"id": w.id, "address": w.address, "balance": w.balance} for w in whales]
    }

@app.get("/api/whales/{wallet_address}")
async def get_single_whale(wallet_address: str, db: AsyncSession = Depends(get_db)):
    """精准探测：捞取特定巨鲸数据 (ORM 引擎驱动)"""
    # ⚡ 工业魔法 2：极其精准的条件查询 (注意这里用的是 ==)
    query = select(Whale).where(Whale.address == wallet_address)
    
    result = await db.execute(query)
    # 提取第一个匹配的晶体对象，如果没找到就返回 None
    whale = result.scalars().first()
    
    # 绝对安全的 404 熔断器 (业务逻辑层)
    if whale is None:
        raise HTTPException(status_code=404, detail="Whale not found in the database")
        
    return {
        "status": "success", 
        "target": wallet_address, 
        "data": {"id": whale.id, "address": whale.address, "balance": whale.balance}
    }


@app.get("/api/whales/{wallet_address}/transactions")
async def get_whale_transactions(
    wallet_address: str, 
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user) # ⚡ 别忘了我们上周装的安检门！
):
    """
    深度打捞机：一次性提取巨鲸及其所有交易流水。
    注意：此接口受到 JWT 密码学力场保护。
    """
    
    # ⚡ 工业魔法：利用 selectinload，告诉数据库“把巨鲸和它的流水打包一次性发给我”
    query = (
        select(Whale)
        .where(Whale.address == wallet_address)
        .options(selectinload(Whale.transactions)) 
    )
    
    result = await db.execute(query)
    whale = result.scalar_one_or_none()
    
    if not whale:
        raise HTTPException(status_code=404, detail="Whale not found in the grid")
        
    # 完美提取：巨鲸的数据 + 属于它的全部流水的数组
    return {
        "status": "success",
        "operator": current_user, # 记录是哪位管理员执行的打捞
        "whale_address": whale.address,
        "balance": whale.balance,
        "transactions": [
            {"id": t.id, "amount": t.amount, "timestamp": t.timestamp} 
            for t in whale.transactions
        ]
    }

# 确保顶部引入了 Transaction 模型 (如果你之前没引入的话)
# from models import Whale, Transaction

@app.get("/api/whales/{wallet_address}/transactions_stream")
async def get_transactions_stream(
    wallet_address: str, 
    skip: int = 0,     # ⚡ 物理阀门 1 (Offset)：跳过前面的多少水流？(默认不跳过)
    limit: int = 50,   # ⚡ 物理阀门 2 (Limit)：这根管道一次最多只允许 50 滴水流过！
    db: AsyncSession = Depends(get_db)
):
    """
    高压水流调节阀：使用 Pagination 技术分页获取交易流水。
    """
    # 第一步：先用极小的算力验证这头巨鲸是否存在
    whale_query = select(Whale).where(Whale.address == wallet_address)
    result = await db.execute(whale_query)
    whale = result.scalar_one_or_none()
    
    if not whale:
        raise HTTPException(status_code=404, detail="Whale not found in the grid")
        
    # 第二步：直接向底层的 Transaction 卫星网络下达【带阀门】的查询指令
    # 工业魔法：我们不再依赖全息映射，而是精准打击！
    tx_query = (
        select(Transaction)
        .where(Transaction.whale_id == whale.id)
        .offset(skip) # 丢弃前 skip 条
        .limit(limit) # 严格截断到 limit 条
    )
    
    tx_result = await db.execute(tx_query)
    transactions = tx_result.scalars().all()
    
    return {
        "status": "success",
        "whale_address": whale.address,
        "returned_records": len(transactions),
        "skip": skip,
        "limit": limit,
        "transactions": [
            {"id": t.id, "amount": t.amount, "timestamp": t.timestamp} 
            for t in transactions
        ]
    }

@app.post("/api/whales/transfer")
@limiter.limit("5/minute")
async def transfer_funds(
    request: Request,             # 🛑 核心修复 1：把名字让给原生的 HTTP Request！
    payload: TransferRequest,     # 🛑 核心修复 2：把你的 Pydantic 模型改名叫 payload！
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    # ⚠️ 核心修复 3：下面所有的 request.xxx 全部要改成 payload.xxx
    print(f"🛡️ Pydantic 安检通过！准备执行转账: {payload.amount} ETH")
    
    sender_result = await db.execute(select(Whale).where(Whale.address == payload.sender_address))
    sender = sender_result.scalars().first()
    
    receiver_result = await db.execute(select(Whale).where(Whale.address == payload.receiver_address))
    receiver = receiver_result.scalars().first()

    if not sender or not receiver:
        raise HTTPException(status_code=404, detail="One or both whales not found.")

    current_balance = float(sender.balance)
    if current_balance < payload.amount: # 改为 payload.amount
        raise HTTPException(status_code=400, detail="Insufficient funds!")

    # 改为 payload.amount
    sender.balance = str(round(current_balance - payload.amount, 2))
    receiver.balance = str(round(float(receiver.balance) + payload.amount, 2))

    # 改为 payload.amount
    new_tx = Transaction(amount=payload.amount, whale_id=sender.id)
    db.add(new_tx)
    await db.commit()

    return {
        "status": "success", 
        "message": f"Successfully transferred {payload.amount} ETH",
        "sender_new_balance": sender.balance,
        "receiver_new_balance": receiver.balance
    }