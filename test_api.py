from fastapi.testclient import TestClient
from api import app  # 物理导入你的 FastAPI 观测台实例

# 实例化测试客户端 (相当于凭空造出了一个没有 UI 界面的幽灵浏览器)
client = TestClient(app)

def test_get_whales_status_code():
    """测试 1：探测 API 的物理连通性"""
    # 幽灵浏览器向你的接口发射 GET 请求
    response = client.get("/api/whales")
    
    # ⚡ 绝对物理断言 (Assert)：
    # 如果 HTTP 状态码不是 200 (成功)，测试仪将立刻熔断并亮起红灯！
    assert response.status_code == 200

def test_get_whales_data_structure():
    """测试 2：探测返回数据的 JSON 晶体结构"""
    response = client.get("/api/whales")
    data = response.json()
    
    # ⚡ 绝对物理断言：
    # 1. 返回的 JSON 里必须包含 "status" 这个外壳
    assert "status" in data
    
    # 2. 状态要么是 "success" (连上数据库)，要么是 "error" (没连上)
    assert data["status"] in ["success", "error"]
    
    # 3. 如果是 success，必须包含 "data" 阵列
    if data["status"] == "success":
        assert "data" in data
        assert isinstance(data["data"], list) # 数据必须是一个列表 (List)Bash