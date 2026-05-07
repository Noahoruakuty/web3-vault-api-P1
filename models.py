from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func 
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
# ⚡ 建立绝对基态：这是所有 3D 蓝图的“母体”

# ⚡ 巨鲸类的 3D 打印蓝图
class Whale(Base):
    # 告诉 ORM，这个蓝图对应 Postgres 金库里的哪一个“抽屉”
    __tablename__ = "whales"

    # 定义粒子的物理属性 (严格对应我们在 init_db.py 里创建的列)
    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(255), unique=True, nullable=False)
    balance = Column(String(50))
    # func.now() 会自动获取数据库当前的时间戳
    last_seen = Column(DateTime, default=func.now())

    transactions = relationship("Transaction", back_populates="whale")
    # 物理观测镜：当我们 print() 这个对象时，让它显示得更直观
    def __repr__(self):
        return f"<Whale(address='{self.address}', balance='{self.balance}')>"

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False) # 交易金额 (比如 50.5 ETH)
    timestamp = Column(DateTime, default=datetime.utcnow) # 交易时间

    # ⚡ 物理锁链 (Foreign Key)：这笔流水属于哪头巨鲸？
    # 它死死锁住了 whales 表里的 id 字段
    whale_id = Column(Integer, ForeignKey("whales.id"))

    # ⚡ 全息反向映射：通过这笔流水，能瞬间定位到母体巨鲸
    whale = relationship("Whale", back_populates="transactions")