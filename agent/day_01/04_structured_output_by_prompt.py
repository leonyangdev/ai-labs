import os
import json

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

system_prompt = """
你是一名工业终端采购需求分析专家。

请从用户输入中提取采购需求。

严格按照以下 JSON 格式返回：

{
    "product_type": "产品类型",
    "scenario": "应用场景",
    "quantity": 采购数量,
    "features": ["功能需求"],
    "max_unit_price": 单台最高预算
}

要求：
1. 只返回 JSON。
2. 不要返回 Markdown。
3. 不要添加任何解释。
4. 用户未提供的信息使用 null。
5. 禁止自行补充用户没有提到的需求。
"""

question = """
我们仓库准备采购100台工业手持终端，
需要支持5G、二维扫码、戴手套操作，
预算每台不超过3000元。
"""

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