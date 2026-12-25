from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field


class ToolArgs(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )


class ListModelsArgs(ToolArgs):
    pass


class GetStockArgs(ToolArgs):
    sku: str = Field(
        min_length=1,
        description="产品型号"
    )


def list_models():
    """查询所有产品型号及参数"""

    return [
        {"sku": "P10", "5g": False, "scanner": True},
        {"sku": "P20", "5g": True, "scanner": True},
        {"sku": "P30", "5g": True, "scanner": True},
        {"sku": "P40", "5g": True, "scanner": False}
    ]



def get_stock(sku: str):

    print("get_stock 工具调用")
    stocks = {
        "P10": 200,
        "P20": 120,
        "P30": 40,
        "P40": 180
    }

    if sku not in stocks:
        return {
            "error": "产品不存在"
        }

    return {
        "sku": sku,
        "stock": stocks[sku]
    }


