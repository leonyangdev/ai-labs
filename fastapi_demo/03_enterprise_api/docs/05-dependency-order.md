# 05 · 依赖的求值顺序：到底谁先谁后

## 我的疑问

> 装饰器注册时建依赖图，这个我接受。但请求进来后，**是谁在调用 `get_user_repository`？**
> 而且我觉得请求时应该是**自顶向下**才对：router 匹配到路径 → 调用 service → 才发现依赖了什么……

## 一句话结论

你的直觉对了一半：**"发现"是自顶向下，"求值"是自底向上**，这是两个阶段。

调用 `get_user_repository` 的是 FastAPI 的 `solve_dependencies()` —— 它在请求时统一调度整棵依赖树。

## 展开

### 1. 请求进入后的完整路径

```
uvicorn
  → FastAPI.__call__（ASGI 入口）
    → 路由表匹配 → 命中 APIRoute
      → APIRoute.app(request)
        → solve_dependencies(dependant)      ← 依赖解析开始
          → 解析出 values = {"payload":..., "service":...}
            → 调用 create_user(**values)
```

### 2. 两个阶段

**阶段一：自顶向下"发现"**

`solve_dependencies` 从 `create_user` 这个节点出发，递归遍历它的子依赖（`dependant.dependencies`）。
这一步只是**走一遍树**，确认"需要哪些东西"，还没有创建任何对象。

**阶段二：自底向上"求值"**

递归回退时，才真正 `await call(...)` 调用工厂函数。因为子依赖必须先算出结果，父依赖才能用它。

```python
async def solve_dependencies(request, dependant, dependency_cache):
    values = {}

    for sub in dependant.dependencies:                 # ① 先递归（向下发现）
        solved = await solve_dependencies(request, sub, dependency_cache)
        result = await call(sub.call, **solved)        # ② 回来时才调用（向上求值）
        values[sub.name] = result

    values.update(parse_own_params(request, dependant))  # ③ 解析自身参数
    return values
```

### 3. 真实执行顺序（本项目）

```
solve_dependencies(create_user)
  └─ 子依赖 service（call = get_user_service）
       递归 solve_dependencies(get_user_service)
         └─ 子依赖 repository（call = get_user_repository）
              递归 solve_dependencies(get_user_repository)
                └─ 子依赖 session（call = get_session）
                     递归 solve_dependencies(get_session)
                       └─ 无子依赖 → 返回 {}
                     ① 调用 get_session()                      ← 第 1 个执行
                     values["session"] = AsyncSession
               ② 调用 get_user_repository(session=...)           ← 第 2 个执行
               values["repository"] = SqlUserRepository
        ② 调用 get_user_service(repository=...)                  ← 第 3 个执行
        values["service"] = UserService
  ③ 解析 create_user 自身参数：payload ← 请求体
  ④ 调用 create_user(service=..., payload=...)                   ← 最后执行
```

结论：**最先被调用的是最底层的 `get_session`，最后才是路由函数本身。**

### 4. 为什么调试时"看起来"像自顶向下

因为日志里 router 的代码先出现（它定义在最上面），但实际上：

- 你在 router 里 `await service.create_user()` 时，**service 早就被构造好了**（在进入 router 之前）。
- 换句话说，依赖注入发生在**进入视图函数之前**，不是在视图函数内部"边执行边注入"。

### 5. 依赖缓存

同一次请求内，相同的依赖默认**只算一次**（`dependency_cache`）。
所以 `get_session` 被多个依赖需要时，拿到的仍是同一个 `AsyncSession` —— 这保证了同一请求内事务上下文一致。

## 对应到本项目

| 位置 | 在依赖链中的角色 |
|---|---|
| [core/database.py](../app/core/database.py) `get_session` | 最底层，第 1 个执行 |
| [users/dependencies.py](../app/features/users/dependencies.py) `get_user_repository` | 第 2 个 |
| 同上 `get_user_service` | 第 3 个 |
| [users/router.py](../app/features/users/router.py) `create_user` | 最后 |

## 易错点

1. 以为"进入路由后才开始注入" —— 注入发生在进入路由**之前**。
2. 在依赖函数里做耗时 IO 却没意识到它每次请求都跑 —— 默认每次请求求值（除非加缓存）。
3. 依赖树写错方向（把 `Depends(get_session)` 写在 service 上而不写在 repository 上）—— 会导致 service 直接摸到 session，破坏分层。