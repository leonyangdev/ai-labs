import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

system_prompt = """
你是一名工业终端采购需求分析专家。

请从用户输入中提取以下信息，以 JSON 格式返回。

字段定义：
- product_type: 产品类型，字符串
- scenario: 应用场景，字符串
- quantity: 采购数量，整数
- features: 功能需求，字符串数组
- max_unit_price: 单台最高预算，数字，单位为人民币元

要求：
1. 必须包含所有字段。
2. 未提供的信息使用 null。
3. 禁止编造用户未提供的信息。
4. 数字字段不要携带单位。
"""

question = """
我们仓库准备采购100台工业手持终端，
需要支持5G、二维扫码、戴手套操作，
预算每台不超过3000元。
"""

schema = {
    "type": "object",
    "properties": {
        "product_type": {
            "type": "string",
            "description": "产品类型"
        },
        "quantity": {
            "type": "integer",
            "description": "采购数量",
            "minimum": 1
        },
        "features": {
            "type": "array",
            "items": {
                "type": "string"
            },
            "description": "所需功能列表"
        },
        "max_unit_price": {
            "type": "number",
            "description": "单台最高预算"
        }
    },
    "required": [
        "product_type",
        "quantity",
        "features",
        "max_unit_price"
    ],
    "additionalProperties": False
}

response = client.chat.completions.create(
    model=os.getenv("MODEL_NAME"),
    messages=[
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": question
        }
    ],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "purchase_requirement",
            "strict": True,
            "schema": schema
        }
    },
    extra_body={
        "enable_thinking": False
    }
)

content = response.choices[0].message.content

print("========= 原始输出 =========")
print(content)
print(type(content))

data = json.loads(content)

print("========= 解析结果 =========")
print(data)
print(type(data))

print("========= 业务数据 =========")
print("采购数量", data["quantity"])
print("产品功能", data["features"])
print("最高预算", data["max_unit_price"])
