# 02 · 类型也是值：`response_model=UserRead` 为什么合法

## 我的疑问

> 装饰器 `@router.post("", response_model=UserRead, ...)` 里，`response_model` 是参数，参数就得是"值"。
> 但 `UserRead` 是个 class，是**类型**不是值吧？类型怎么能当参数值传？
>
> 另外 `print(type(UserRead))` 输出 `<class 'pydantic...ModelMetaclass'>`，
> 之前说 `type(UserRead)` 是 `<class 'type'>` 是不对的吧？什么叫"动态类型语言，类型在运行时就是普通对象"？
>
> 最后：`-> User` 和 `response_model=UserRead` 不一致时按谁？User 字段多了少了怎么办？

## 一句话结论

**Python 里 class 本身就是对象**（是 `type` 或其子类的实例），所以它当然可以作为值传递。
`type(UserRead)` 是 Pydantic 的元类 `ModelMetaclass`，而 `ModelMetaclass` 继承自 `type`，所以"class 是 type 的实例"这个大前提仍然成立，只是对 Pydantic 模型要更精确一点。

**序列化时以 `response_model` 为准，`-> User` 只是类型提示。**

## 展开

### 1. `class` 是对象，不是"语法标签"

```python
class Foo: pass
print(type(Foo))          # <class 'type'>     ← 普通类，是 type 的实例

class UserRead(BaseModel): ...
print(type(UserRead))     # <class 'pydantic...ModelMetaclass'>
print(isinstance(UserRead, type))   # True         ← 元类继承自 type
```

所以：

```python
def f(cls):           # cls 是参数，接收一个"值"
    print(cls.__name__)

f(UserRead)           # 合法，传的就是 UserRead 这个对象
```

### 2. 什么叫"动态类型语言"

```python
x = 1
x = "hello"      # 同一个名字改指向 str 对象，合法
x = [1, 2]       # 再改指向 list 对象，仍然合法
```

- 变量不绑定类型，只绑定对象；类型信息挂在**对象**上（`type(obj)`）。
- 类、函数、模块在这个模型里也都是对象 —— 所以能放进列表、当参数、赋给变量。
- 对比 C/Java：类型主要是**编译期**概念，`UserRead.class` 不能当普通值随便传（Java 要 `Class<UserRead>` 反射对象）。

### 3. 两种"类型"别混：注解 vs 运行时值

```python
@router.post("/users", response_model=UserRead)     # ← 运行时值：真的把 UserRead 对象传进去
async def create_user(...) -> User:                 # ← 类型注解：只是字符串化的元数据
    ...
```

| | 存在哪 | 谁读 | 影响什么 |
|---|---|---|---|
| `response_model=UserRead` | 函数的默认参数/路由配置 | FastAPI | **真正决定**响应结构 |
| `-> User` | `__annotations__` | 类型检查器，FastAPI 只做记录 | 基本不影响序列化 |

### 4. 两者不一致时：按 `response_model`

`response_model` 优先，`-> User` 被覆盖。具体有三种情况：

| 情况 | 结果 |
|---|---|
| **User 字段比 UserRead 多** | 多出来的字段被丢弃 → 白名单式过滤，天然防泄露 |
| **User 字段比 UserRead 少** | 缺必填字段 → 抛 `ValidationError`（500 或 422，取决于位置） |
| **同名字段类型不一致** | 能转换就转换（如 `"199.90"` → `Decimal`），不能转换则报错 |

举例：`User` 有 `password_hash`，`UserRead` 没声明它 → 响应里**永远不会出现** `password_hash`。这正是 ORM 模型和响应模型必须分开的原因。

## 对应到本项目

[users/router.py](../app/features/users/router.py)：

```python
@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, service: UserServiceDep) -> User:
    return await service.create_user(payload)
```

- 返回的是 **ORM 的 `User` 对象**
- 响应实际输出的是 **`UserRead` 的字段**
- 两者通过 `UserRead.model_config = ConfigDict(from_attributes=True)` 衔接（见下一篇）

## 易错点

1. 以为 `-> User` 决定响应结构 —— 不，`response_model` 才决定。
2. 以为 `type(UserRead)` 不是 `type` 就推翻了"类是对象" —— 元类也是 `type` 的子类，结论不变。
3. 把 ORM 模型直接当 `response_model` 用 —— 字段会全量暴露，`is_active`、`password_hash` 这类内部字段容易泄露。