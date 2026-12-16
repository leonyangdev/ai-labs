# 03 · `response_model` 的底层序列化

## 我的疑问

> 既然写了 `response_model=UserRead`，那序列化"抹平"时，底层肯定是拿 `UserRead` 当说明书，
> 按它的字段结构去读 `User` 对象吧？我想知道底层大概是怎么做的。

## 一句话结论

链路是：**`serialize_response` → `ModelField.serialize()` → Pydantic `model_validate(..., from_attributes=True)`**。
`UserRead` 是一份"取数说明书"，不是被赋值到对象上；它规定了"只读哪些字段、每个字段什么类型"。

## 展开

### 1. 三个阶段

**① 路由注册时：把类变成"字段描述对象"**

```python
@router.post("/users", response_model=UserRead)
```

FastAPI 在注册路由时读取 `response_model`，为它创建一个 Pydantic `ModelField`（Pydantic v2 内部叫 `FieldInfo` + core schema）。
之后每个请求都复用这份已经编译好的描述，不重复解析类。

**② 请求结束时：调用序列化入口**

```python
# fastapi/routing.py 里的真实逻辑（简化）
async def serialize_response(field, response_content, ...):
    if field:
        return field.serialize(response_content, ...)
    return jsonable_encoder(response_content)
```

`field` 就是由 `response_model=UserRead` 生成的那个对象。没有声明 `response_model` 时才走 `jsonable_encoder`。

**③ Pydantic 内部：三小步**

```python
model_config = ConfigDict(from_attributes=True)   # 关键开关
```

1. **按字段名取值**：对 `UserRead` 的每个字段，`getattr(user_obj, "name")`、`getattr(user_obj, "email")`…
   —— 这就是 `from_attributes=True` 的作用：允许从**对象属性**读，而不是要求传入 dict。
2. **类型校验与转换**：`Decimal` 字段收到 `"199.90"` 会转成 `Decimal("199.90")`；不合法直接报 `ValidationError`。
3. **生成最终结构**：只包含 `UserRead` 声明的字段 → 序列化成 JSON。

### 2. 用图看更清楚

```
service.create_user() 返回 ORM User 对象
        │   (id, name, email, role, is_active, created_at, password_hash…)
        ▼
serialize_response(field=<UserRead 的 ModelField>)
        │
        ▼
field.serialize(user_obj)
        │
        ├─ getattr(user, "id")          → 1
        ├─ getattr(user, "name")        → "小明"
        ├─ getattr(user, "email")       → "ming@example.com"
        ├─ getattr(user, "role")        → "member"
        ├─ getattr(user, "is_active")   → True
        ├─ getattr(user, "created_at")  → datetime(...)
        └─ （没有 password_hash 这一项，所以永远不会被读）
        │
        ▼
JSON: {"id":1,"name":"小明","email":"...","role":"member","is_active":true,"created_at":"..."}
```

### 3. 为什么叫"白名单式序列化"

- **白名单**：只有 `UserRead` 里写了的字段才会出现在响应里。
- 对比"黑名单"（先全量转 dict 再删敏感字段）——黑名单容易漏，白名单天然安全。

### 4. `from_attributes=True` 不加会怎样

```python
class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ...
```

不加的话，Pydantic 只接受 dict 或同名关键字参数，直接把 ORM 对象传给它会在校验阶段失败（响应 500）。
这也是为什么 `schemas.py` 里几乎每个响应模型都带这一行。

## 对应到本项目

| 位置 | 作用 |
|---|---|
| [users/schemas.py](../app/features/users/schemas.py) `UserRead` | 声明响应字段（白名单）+ `from_attributes=True` |
| [users/router.py](../app/features/users/router.py) `response_model=UserRead` | 把类交给 FastAPI 生成 `ModelField` |
| [users/service.py](../app/features/users/service.py) 返回值 | 返回 ORM 对象，自身不做任何转换 |

注意 `UserRead` 里没有 `password_hash` 这类字段 —— 即使模型里以后加了，也不会自动出现在响应中，**新增字段必须显式写进 schema**。

## 易错点

1. 以为 FastAPI 会"修改" ORM 对象 —— 它只读属性，生成一个新 dict。
2. 忘了 `from_attributes=True`，把 ORM 对象直接返回 → 报校验错误。
3. 在 router 里手动 `UserRead.model_validate(user)` 再返回 —— 和交给 `response_model` 效果一样，但多写一步；只有在需要提前处理时才这么做。