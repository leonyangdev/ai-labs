# 04 · 依赖注入：`service` 参数到底是谁给的

## 我的疑问

> router 里：
> ```python
> @router.post("", response_model=UserRead, ...)
> async def create_user(payload: UserCreate, service: UserServiceDep) -> User:
>     return await service.create_user(payload)
> ```
> 第二个参数 `service` 是哪来的？就算是装饰器注入的，装饰器**怎么知道**该注入哪个 service？
> 只靠我写的 `UserServiceDep` 就知道吗？

## 一句话结论

`UserServiceDep` 不是普通类型别名，而是 `Annotated[UserService, Depends(get_user_service)]`。
FastAPI **只认元数据里的 `Depends(get_user_service)`** —— 也就是"调用哪个函数来造这个值"。注册时读签名建依赖树，请求时按树调用工厂函数。

## 展开

### 1. `UserServiceDep` 展开后是什么

```python
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
```

| 部分 | 给谁看 | 作用 |
|---|---|---|
| `UserService` | 类型检查器 / IDE | `service.create_user(...)` 有提示、有检查 |
| `Depends(get_user_service)` | **FastAPI** | 明确指定"用 `get_user_service` 这个可调用对象构造依赖" |

所以回答你的问题：**不是"靠 UserServiceDep 猜"，而是你把工厂函数显式写在了元数据里。**

### 2. 注册阶段：读签名，建依赖树

FastAPI 在 `include_router` / 装饰器执行时，会用 `inspect.signature(create_user)` 看每个参数：

```python
create_user
  ├─ payload: UserCreate                     → 普通参数：从请求体解析
  └─ service: Annotated[UserService,
                        Depends(get_user_service)]   → 依赖节点
                          │
                          └─ get_user_service
                               └─ repository: Annotated[UserRepository, Depends(get_user_repository)]
                                    └─ get_user_repository
                                         └─ session: Annotated[AsyncSession, Depends(get_session)]
```

这棵树在**服务启动时**就建好了，存在路由对象里（`dependant`）。请求期间只是遍历，不再做反射。

### 3. "用哪个实现"写在哪

```python
# app/features/users/dependencies.py
async def get_user_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepository:
    return SqlUserRepository(session)     # ← 实现写死在这一行
```

这就是为什么整套架构里**只有装配层认识 `SqlUserRepository`**：

- `service` 只声明要一个 `UserRepository`（接口）
- 到底给 SQL 实现还是内存实现，由依赖函数决定

### 4. 测试为什么能整体替换

```python
app.dependency_overrides[get_user_service] = lambda: fake_service
```

`dependency_overrides` 的 key 是 **`Depends(...)` 里的那个 callable 对象本身**（这里是 `get_user_service`），不是字符串、也不是类型。
所以测试里把 `get_user_service` 换掉，整条依赖链的下游（repository、session）都不会被创建 —— 数据库彻底不参与。

### 5. 和 Spring 的区别

| | Spring | FastAPI |
|---|---|---|
| 怎么找依赖 | 按**类型**在容器里自动查找 Bean | 按你写的 **`Depends(callable)`** 显式查找 |
| 找不到时 | 启动失败 | 参数变成必填的查询/请求体参数（或启动时报错，取决于写法） |
| 同一个类型有多个实现 | 需要 `@Qualifier` 区分 | 写不同工厂函数即可 |
| 作用域 | singleton / request 等 | 默认每次请求重新求值（可配 `use_cache`） |

FastAPI **不做"自动装配"**，它只执行你给的 callable。好处是显式、可读；代价是工厂函数得自己写。

## 对应到本项目

| 文件 | 内容 |
|---|---|
| [users/dependencies.py](../app/features/users/dependencies.py) | `get_user_repository` / `get_user_service` / `UserServiceDep` |
| [users/router.py](../app/features/users/router.py) | 参数写 `service: UserServiceDep` |
| [tests/conftest.py](../tests/conftest.py) | `dependency_overrides` 替换成内存实现 |

## 易错点

1. 把 `UserServiceDep` 当成"类型别名"直接实例化 —— 它只是注解，不能 `UserServiceDep()`。
2. `Depends` 写在返回值位置（`-> Depends(...)`）—— 那是另一种用法（生成器依赖），容易误解。
3. 依赖函数写成普通函数却 `await` 它 —— `async def` 依赖由 FastAPI 负责 await，调用方不用管。