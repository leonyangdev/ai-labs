# 07 · 分层架构对比：FastAPI / Spring Boot / MVC

> ⚠️ **本篇为补充内容**。分享页在最后一轮提问处就结束了，DeepSeek 的回答没有呈现出来。
> 下面按同一技术标准补写，结论可以独立验证。

## 我的疑问

> Protocol 那三个好处还是没完全看懂（→ 见 [06](06-protocol-duck-typing.md) 第 4 节）。
> 另外想搞清楚：FastAPI 开发后端应用，上面这套分层怎么理解？
> 我觉得 FastAPI 用的是三层架构，那 Spring Boot 用的是什么架构？还有 MVC 是什么？

## 一句话结论

- **FastAPI 项目**（包括本仓库）：典型三层 —— `router`（表现层）/ `service`（业务层）/ `repository`（数据访问层）。**框架不强制，是约定**。
- **Spring Boot**：同样是分层架构（Controller / Service / Repository），额外由 IoC 容器负责装配、AOP 负责横切；它的 **Web 层**用的是 Spring MVC。
- **MVC**：一种**表现层内部**的组织模式（Model-View-Controller），和"三层架构"不是同一维度，可以叠加使用。

## 展开

### 1. 三层架构是什么

按"职责"纵向切三刀：

| 层 | 职责 | 本项目对应 | Spring Boot 对应 |
|---|---|---|---|
| 表现层 | 接收请求、参数校验、返回响应 | `features/*/router.py` | `@RestController` |
| 业务层 | 业务规则、事务编排 | `features/*/service.py` | `@Service` |
| 数据访问层 | SQL、持久化 | `features/*/repository.py` | `@Repository` / MyBatis `Mapper` |

再往下还有"基础设施层"（数据库连接、配置、日志），本项目的 [core/](../app/core) 就是这个角色。

### 2. MVC 是什么

MVC 解决的是**"界面怎么组织"**：

| 角色 | 职责 | 在 Web 后端里通常变成 |
|---|---|---|
| Model | 数据与业务模型 | 领域对象 / 实体 |
| View | 展示 | JSON 响应（被序列化的那层） |
| Controller | 接收输入、调度 | 路由处理函数 |

关键点：**MVC 是表现层的模式，不是全应用的分层方式。**
所以"FastAPI 用三层架构，Spring Boot 用 MVC"这个对比其实不成立 —— 两者不在同一个维度：

```
分层架构（纵向，管职责）
├── 表现层  ← 这里可以用 MVC 组织
├── 业务层
└── 数据访问层
```

### 3. Spring Boot 到底"是什么架构"

准确说法是：**分层架构 + 依赖注入容器 +（Web 层）Spring MVC**。

```java
@RestController                     // 表现层
class UserController {
    private final UserService service;
    UserController(UserService service) { this.service = service; }  // 构造器注入

    @PostMapping("/users")
    UserRead create(@RequestBody UserCreate body) {
        return service.create(body);
    }
}

@Service                            // 业务层
class UserService { ... }

@Repository                         // 数据访问层
interface UserRepository extends JpaRepository<User, Long> { }
```

对照本项目的 FastAPI 版本：

```python
@router.post("", response_model=UserRead)      # 表现层
async def create_user(payload: UserCreate, service: UserServiceDep) -> User:
    return await service.create_user(payload)

class UserService: ...                          # 业务层，构造器注入（依赖 Protocol）

class SqlUserRepository: ...                    # 数据访问层
```

结构几乎一一对应。

### 4. 两者的关键差异

| 维度 | Spring Boot | FastAPI |
|---|---|---|
| 分层是否强制 | 容器/注解生态强约束 | **无强制**，纯约定 |
| 依赖装配 | 按类型自动扫描 Bean | 手写 `Depends(callable)` |
| 事务管理 | `@Transactional` 声明式 | 自己控制 `session.commit()` |
| 横切能力 | AOP（切面） | 中间件 / 依赖 |
| 接口与实现绑定 | 接口 + 容器找实现 | `Protocol` + 装配函数 |
| 迁移成本 | 换实现改配置即可 | 换实现改依赖函数一行 |

FastAPI 的自由度更高，代价是**分层必须靠团队约定和 code review 守住** —— 框架不会拦你在 router 里直接写 SQL。

### 5. 本项目分层为什么这么落

```
HTTP 语义        → router      只认 HTTP
业务规则         → service     只认领域异常
SQL / ORM       → repository  只认 session
表结构           → models      只认 Base
接口契约         → schemas     什么都不认
横切能力         → core        谁都不依赖
```

依赖方向严格单向：`router → service → repository → models`。
这就是三层架构 + 依赖倒置（DIP）在 Python 里的具体形态。

## 对应到本项目

| 概念 | 文件 |
|---|---|
| 表现层 | [features/users/router.py](../app/features/users/router.py) |
| 业务层 | [features/users/service.py](../app/features/users/service.py) |
| 数据访问层 | [features/users/repository.py](../app/features/users/repository.py) |
| 基础设施层 | [core/](../app/core) |
| 依赖装配 | [features/users/dependencies.py](../app/features/users/dependencies.py) |

## 易错点

1. 把"MVC"和"三层架构"当成二选一 —— 它们是不同维度，Spring MVC 只是表现层实现方式。
2. 以为 FastAPI 有"官方分层规范" —— 没有。官方教程给的是模板，落地靠约定。
3. 在 router 里直接 `session.execute(...)` —— 编译能过、运行能跑，但分层已经破了，后续换库/加缓存会连锁改动。
4. 把 `service` 写成"只转发 repository 的壳" —— 那说明业务规则还没沉淀出来，这时候分层收益有限，但不要因此把业务规则塞回 router。