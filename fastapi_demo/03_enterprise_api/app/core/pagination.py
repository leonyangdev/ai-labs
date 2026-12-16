"""通用分页：入参用 PageParams，出参用 Page[T]，各 feature 直接复用。"""
from typing import Annotated, Generic, TypeVar

from fastapi import Depends, Query
from pydantic import BaseModel, Field

T = TypeVar("T")


class PageParams(BaseModel):
    offset: int = Field(default=0, ge=0, description="跳过多少条")
    limit: int = Field(default=20, ge=1, le=100, description="本次返回多少条")


def page_params(
    offset: Annotated[int, Query(ge=0, description="跳过多少条")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="本次返回多少条")] = 20,
) -> PageParams:
    """把两个 query 参数打包成一个对象，service 层不必关心它们来自 query 还是 body"""
    return PageParams(offset=offset, limit=limit)


PageDep = Annotated[PageParams, Depends(page_params)]


class Page(BaseModel, Generic[T]):
    total: int = Field(description="满足条件的总条数")
    items: list[T] = Field(description="当前页数据")