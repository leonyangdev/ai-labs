import json
import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ConfigDict, Field, ValidationError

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


class PurchaseRequirement(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    product_type: str | None = Field(
        description="产品类型"
    )

    scenario: str | None = Field(
        description="应用场景"
    )

    quantity: int | None = Field(
        gt=0,
        description="采购数量"
    )

    features: list[str] | None = Field(
        description="所需功能列表"
    )

    max_unit_price: float | None = Field(
        gt=0,
        description="单台最高预算"
    )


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
        "type": "json_object"
    },
    extra_body={
        "enable_thinking": False
    }
)

content = response.choices[0].message.content

print("========= 原始输出 =========")
print(content)
print(type(content))

try:

    requirement = PurchaseRequirement.model_validate_json(
        content
    )

    print(f"requirement: {requirement}")
    print(type(requirement))

    print(f"采购数量: {requirement.quantity}")
    print(type(requirement.quantity))

    print(f"产品功能: {requirement.features}")

    print(f"最高预算: {requirement.max_unit_price}")
    print(type(requirement.max_unit_price))

    print(
        json.dumps(
            PurchaseRequirement.model_json_schema(),
            ensure_ascii=False,
            indent=4
        )
    )

except ValidationError as e:

    print("模型返回的数据校验失败")

    print(e)

# Error Case

data = {
    "product_type": "工业手持终端",
    "scenario": "仓储",
    "quantity": 100,
    "features": "5G",
    "max_unit_price": 3000,
    "unknown_field": "额外字段"
}

"""
pydantic_core._pydantic_core.ValidationError: 2 validation errors for PurchaseRequirement
features
  Input should be a valid list [type=list_type, input_value='5G', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/list_type
unknown_field
  Extra inputs are not permitted [type=extra_forbidden, input_value='额外字段', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/extra_forbidden
"""

PurchaseRequirement.model_validate(data)
