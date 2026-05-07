from database import engine, Base
import models # 把你的图纸引进来，这样 Base 的登记册里就有数据了

# 下达指令：引擎啊，按照 Base 登记册里的图纸，把所有的表都给我建出来！
Base.metadata.create_all(bind=engine)