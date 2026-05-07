from pydantic import BaseModel, Field, field_validator

# 这是一个极其严格的请求体验证模型
class TransferRequest(BaseModel):
    sender_address: str = Field(..., min_length=10, description="发送方钱包地址")
    receiver_address: str = Field(..., min_length=10, description="接收方钱包地址")
    
    # ⚡ 绝对防御 1：金额必须严格大于 0 (gt=0 代表 greater than 0)
    # 彻底杜绝恶意用户传入 -100 企图反向偷钱的漏洞！
    amount: float = Field(..., gt=0, description="转账金额必须为正数")

    # ⚡ 绝对防御 2：逻辑级拦截器
    # 极其聪明的防呆设计：巨鲸绝不能给自己转账！
    @field_validator('receiver_address')
    @classmethod
    def check_addresses_not_same(cls, receiver, info):
        # 提取已经校验过的发送方地址
        sender = info.data.get('sender_address')
        if sender and receiver == sender:
            raise ValueError("Invalid operation: Sender and Receiver addresses cannot be identical.")
        return receiver