# 01 · Annotated 是什么

## 我的疑问

> 给我讲讲 Python 的 `Annotated`。

## 一句话结论

`Annotated[T, 元数据...]` 是 **PEP 593**（Python 3.9+）引入的注解形式：**类型仍然是 `T`，后面挂的东西只是元数据**。类型检查器只看 `T`，运行时（框架）可以读取那些元数据。

## 展开

### 1. 基本语法

```python
from typing import Annotated

# 类型检查器把它当 int；运行时能取出"正整数"这条说明
PositiveInt = Annotated[int, "正整数"]
```

三部分：

| 位置 | 含义 | 谁在用 |
|---|---|---|
| `Annotated` | 包装器 | — |
| `int` | 真实类型 | mypy / pyright / IDE |
| `"正整数"` | 元数据（可以有多个，任意对象） | 运行时读元数据的库（FastAPI、Pydantic） |

### 2. 怎么把元数据读出来

```python
from typing import Annotated, get_args, get_origin, get_type_hints

Age = Annotated[int, {"min": 0, "max": 150}]

print(get_origin(Age))   # <class 'typing.Annotated'>
print(get_args(Age))     # (int, {'min': 0, 'max': 150})   ← 第一个是真实类型，后面全是元数据
print(Age.__metadata__)  # ({'min': 0, 'max': 150},)        ← 私有属性，类型检查器会告警
```

> 实践建议：用 `get_args()` / `get_type_hints(..., include_extras=True)`，不要直接用 `__metadata__`。后者是私有属性，BasedPyright 会报 `reportAttributeAccessIssue`。

### 3. 三个容易忽略的细节

**① 嵌套会自动扁平化**

```python
Inner = Annotated[int, "inner"]
Outer = Annotated[Inner, "outer"]
print(Outer.__metadata__)   # ('inner', 'outer')   ← 不是嵌套元组
```

**② 顺序敏感**

```python
A = Annotated[int, "a", "b"]
B = Annotated[int, "b", "a"]
assert A != B   # 顺序不同就不相等
```

**③ 不会自动去重**

```python
Annotated[int, "x", "x"].__metadata__   # ('x', 'x')
```

### 4. 和相似概念的区别

| 写法 | 类型检查 | 运行时行为 |
|---|---|---|
| `x: int` | ✅ | 无 |
| `Annotated[int, "说明"]` | ✅ 仍按 int 检查 | 可以读元数据 |
| `NewType("UserId", int)` | ✅ 视为不同子类型 | 运行时不创建新类型（恒等函数） |
| `# type: ignore` / `@no_type_check` | ❌ 关掉检查 | 无 |

### 5. 为什么 FastAPI 到处都用它

FastAPI 的参数声明依赖 `Annotated` 把「类型」和「框架指令」分开：

```python
@app.get("/items/")
async def read_items(
    q: Annotated[str | None, Query(alias="q")] = None,
):
    return {"q": q}
```

`str | None` 给类型检查器看，`Query(alias="q")` 给 FastAPI 看。**两者写在同一个参数上，互不干扰。**

## 对应到本项目

[users/dependencies.py](../app/features/users/dependencies.py) 最后一行：

```python
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
```

- `UserService` → 给 mypy/pyright 看，`service.create_user(...)` 有类型提示
- `Depends(get_user_service)` → 给 FastAPI 看，决定"去哪拿这个 service"

这就是下一篇 [02 · 类型也是值](02-type-is-value.md) 要展开的地方。

## 易错点

1. 以为 `Annotated` 会做校验 —— **不会**，它只挂元数据，校验是 Pydantic/FastAPI 读元数据之后自己做的。
2. 以为元数据会被"嵌套保留" —— 实际会扁平化。
3. 在普通函数里写 `Annotated[int, ...]` 却期待它生效 —— 必须有库去读它，否则和 `int` 没区别。