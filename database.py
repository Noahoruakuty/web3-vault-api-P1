from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

import os
from dotenv import load_dotenv

# ⚡ 点火：让 Python 去读取 .env 文件里的机密配置
load_dotenv()

# ⚡ 从系统环境变量中安全提取数据库连接
DATABASE_URL = os.getenv("DATABASE_URL")

# 物理级防御：如果忘了配置环境变量，直接让程序极其惨烈地崩溃，绝不带病运行！
if not DATABASE_URL:
    raise ValueError("🚨 FATAL ERROR: DATABASE_URL is not set in environment variables!")

# ... 下面继续你原来的 engine 和 session_maker 初始化 ...
# ⚡ 建造核反应堆核心 (Async Engine)
# echo=True 会在终端里把你所有的 Python 操作自动翻译并打印成 SQL 语句，极其适合调试！
engine = create_async_engine(DATABASE_URL, echo=True)

# ⚡ 建造水管分配中心 (Session Local)
# 每次 API 收到请求，我们都会从这里拿一根拥有 ORM 能力的“智能水管” (Session)
async_session = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# 提供给 models.py 继承的绝对基态
Base = declarative_base()

# ⚡ 物理依赖注入 (Dependency Injection)：获取智能水管的函数
async def get_db():
    async with async_session() as session:
        yield session