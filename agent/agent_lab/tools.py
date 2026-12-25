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
