import os
import json

from dotenv import load_dotenv
from openai import OpenAI

# load_dotenv() 默认情况下，系统环境变量优先于 .env 文件。
# load_dotenv(override=True) 表示忽略系统环境变量，优先使用 .env 文件中的变量。
load_dotenv(override=True)

# 初始化客户端
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

# 构建消息
messages = [
    {
        "role": "system",
        "content": "你是一名专业的工业终端售前工程师。"
    },
    {
        "role": "user",
        "content": "你好，我叫 Leon，请介绍一下你自己。"
    }
]

# 构建请求参数
params = {
    "model": os.getenv("MODEL_NAME"),
    "messages": messages,
    "extra_body": {
        "enable_thinking": False
    }
}

# 打印请求参数
print("=========== 请求参数 ===========")

print(json.dumps(
    params,
    ensure_ascii=False,
    indent=4
))

# 调用大模型
response = client.chat.completions.create(**params)

# 打印完整响应
print("=========== 完整响应 ===========")

print(response.model_dump_json(indent=4))

# 获取模型回答
print("=========== 模型回答 ===========")

print(response.choices[0].message.content)