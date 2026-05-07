from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt
# (保留昨天 passlib 的 import 和 pwd_context 代码)

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError # 专门用来捕获门票造假的异常



# ☢️ 核心防伪钢印 (SECRET_KEY)：
# 这是一个极其危险的“放射性同位素”，绝对不能泄露。
# 在生产环境中，它必须存放在 .env 文件里。今天为了测试，我们先硬编码。
# 你可以用这个命令生成一个极其安全的随机秘钥: openssl rand -hex 32
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 # 通行证默认 30 分钟后物理销毁
# ⚡ 实例化核心引擎：告诉系统我们采用目前业界最坚固的 bcrypt 算法
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    粉碎机：接收明文密码（如 "supersecret"），返回极度混乱的哈希乱码。
    我们要把这个乱码存进 Postgres 金库，绝不存明文！
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    安检门比对器：当用户登录时，拿他刚刚输入的明文密码，
    和数据库里存的乱码进行“哈希碰撞”。匹配则返回 True，否则 False。
    """
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """
    电子通行证签发机：接收用户数据 (比如 {"sub": "lambda_admin"})，
    盖上防伪钢印，输出一串有效期内的 JWT 令牌。
    """
    to_encode = data.copy() # 复制一份数据，避免修改原始物理状态
    
    # 计算过期时间戳
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
    to_encode.update({"exp": expire}) # 将过期时间注入载荷
    
    # 核心动作：用密码学算法进行物理签名
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    电子闸机：FastAPI 会自动从 HTTP 头部的 Authorization 字段里扣出 Token。
    我们在这里尝试用 SECRET_KEY 去解密它。
    """
    # 提前准备好“物理弹射器”，一旦发现票不对，立刻弹射并返回 401
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 核心解密动作：用你的防伪钢印 (SECRET_KEY) 验票
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        # 如果 Token 过期了，或者被人篡改了，jwt.decode 会物理引爆 JWTError
        raise credentials_exception
        
    return username # 如果一切顺利，放行！并告诉后面的程序这个用户是谁


