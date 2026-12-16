# DOCS：把 DeepSeek 对话整理成项目文档

这组文档来自一份 DeepSeek 分享对话（[原链接](https://chat.deepseek.com/share/y9x7gyqi2o0g8hgd0z)），内容围绕本目录 `03_enterprise_api` 的实现原理展开，共 7 个问题。

整理方式：**按"我提出的疑问 → DeepSeek 的结论 → 对应到本项目的哪段代码"组织**，方便回头查。

## 阅读顺序

| 序号 | 文档 | 核心问题 | 对应代码 |
|---|---|---|---|
| 01 | [Annotated 是什么](01-annotated.md) | `Annotated[T, x]` 的 x 到底是什么，怎么被读出来 | [users/dependencies.py](../app/features/users/dependencies.py) |
| 02 | [类型也是值：response_model 为什么能传类](02-type-is-value.md) | 类型怎么能当参数值；`-> User` 和 `response_model` 谁说了算 | [users/router.py](../app/features/users/router.py) |
| 03 | [response_model 的底层序列化](03-response-model-serialization.md) | ORM 对象是怎么被"抹平"成 UserRead 的 | [users/schemas.py](../app/features/users/schemas.py) |
| 04 | [依赖注入：service 参数从哪来](04-dependency-injection.md) | 装饰器怎么知道注入哪个 service | [users/dependencies.py](../app/features/users/dependencies.py) |
| 05 | [依赖的求值顺序](05-dependency-order.md) | 是自顶向下还是自底向上；谁调用了 `get_session` | [core/database.py](../app/core/database.py) |
| 06 | [Protocol 与鸭子类型](06-protocol-duck-typing.md) | `Protocol` 和 `ABC` 的区别、为什么测试能免数据库 | [users/repository.py](../app/features/users/repository.py) |
| 07 | [分层架构对比：FastAPI / Spring / MVC](07-layering-comparison.md) | 三层架构、MVC、Spring Boot 各自指什么 | [app/](../app) 整体 |

## 一张图记住依赖路径

```
HTTP 请求
  ↓
router.create_user(payload, service)
  ↓  依赖注入自动装配（Annotated + Depends）
service.create_user(payload)          ← 业务规则，抛领域异常
  ↓
repository.get_by_email / create      ← 只写 SQL，翻译 IntegrityError
  ↓
SQLAlchemy + aiomysql → MySQL
  ↓
返回值沿调用栈回传
  ↓
response_model=UserRead 做白名单式序列化
  ↓
JSON 响应
```

## 说明

- 01～06 是对分享页原文的整理与重述，技术结论保持一致。
- **07 是补充内容**：分享页在最后一轮提问处就结束了，DeepSeek 的回答没有呈现，因此该篇由我按同一技术标准补写，并明确标注了这一点。
- 文档里引用的代码片段来自讨论过程中使用的示例，和仓库里的实际实现可能存在细微差别（例如分享对话里 `UserRepository` 只列了 3 个方法，仓库里是 7 个），以仓库代码为准。