# 1. 引擎底座：使用官方极其轻量的 Python 3.12 瘦身版镜像
FROM python:3.12-slim

# 2. 设定集装箱内的工作台目录
WORKDIR /app

# 3. 极其聪明的缓存策略：先把弹药清单拿进来
COPY requirements.txt .

# 4. 在集装箱里安装所有的依赖库 (不留缓存垃圾，极其省空间)
RUN pip install --no-cache-dir -r requirements.txt

# 5. 把你的所有代码 (api.py, database.py 等) 搬进集装箱
COPY . .

# 6. 暴露 8000 端口，让外部可以访问
EXPOSE 8000

# 7. 点火指令：当集装箱落地启动时，执行这行命令！
# 注意：在 Docker 里必须绑定到 0.0.0.0，否则外部绝对连不上！
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]