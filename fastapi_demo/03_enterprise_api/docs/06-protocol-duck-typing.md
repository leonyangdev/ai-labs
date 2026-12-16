# 06 · Protocol 与鸭子类型

## 我的疑问

> `class UserRepository(Protocol)` 和 `class SqlUserRepository` 以及所谓的"鸭子类型"，讲讲？
>
> 追问：这俩本来就写在同一个文件里，根本不需要 import，你说的"好处"是什么？
> "把实现搬过来不用改类型声明"没看懂，好处二、好处三也没看懂。

## 一句话结论

- **鸭子类型**：不看"你是谁"，只看"你会什么"（有没有对应方法）。
- **`Protocol`**：把这份运行时哲学**写成静态类型契约**，让 mypy/pyright 在开发期就能检查"形状对不对"，而**不需要实现类显式继承**。

## 展开

### 1. 鸭子类型

```python
class Duck:
    def quack(self): return "quack"

class Person:
    def quack(self): return "我在学鸭子叫"

def make_it_quack(thing):
    print(thing.quack())

make_it_quack(Duck())     # 可以
make_it_quack(Person())   # 也可以 —— 有 quack() 就够了
```

Python 运行时从不检查"你是不是 Duck 的子类"，只要方法在就行。

### 2. Protocol：给鸭子类型加上类型检查

```python
from typing import Protocol

class UserRepository(Protocol):
    async def get(self, user_id: int) -> User | None: ...
    async def get_by_email(self, email: str) -> User | None: ...
    async def create(self, name: str, email: str, role: UserRole) -> User: ...

class SqlUserRepository:          # 注意：没有写 (UserRepository)
    async def get(self, user_id: int) -> User | None: ...
    ...

def use_repo(repo: UserRepository): ...

use_repo(SqlUserRepository(session))   # mypy 检查通过：形状对得上
```

这叫**结构化子类型（structural subtyping）**：不看血缘，看形状。

### 3. 和 ABC 的区别

```python
from abc import ABC, abstractmethod

class UserRepository(ABC):                 # 名义子类型
    @abstractmethod
    async def get(self, user_id: int) -> User | None: ...

class SqlUserRepository(UserRepository):   # 必须显式继承，否则不算
    ...
```

| | `Protocol` | `ABC` |
|---|---|---|
| 判定依据 | 有没有这些方法 | 有没有继承 |
| 实现类要 import 接口吗 | 不需要 | 必须 |
| 能约束第三方/内置类型吗 | 能 | 不能（改不了别人） |
| 运行时有约束吗 | 无（除非 `@runtime_checkable`） | 有（不实现抽象方法就实例化失败） |
| 适合 | 依赖倒置、测试替身 | 需要强制实现模板方法 |

### 4. 你质疑的三个"好处"，重新解释

**① "同一个文件里，不需要 import，算什么好处？"**

单看这个文件确实没好处。真正的好处出现在**别的模块**：

```python
# service.py
from app.features.users.repository import UserRepository   # 只 import 接口
class UserService:
    def __init__(self, repository: UserRepository) -> None: ...
```

`service.py` **从头到尾没有 import `SqlUserRepository`**。如果它需要继承 ABC 才能算实现，那 `repository.py` 里就必须 `class SqlUserRepository(UserRepository)`，接口和实现被强行绑在一起 —— 现在它们只是一个文件里的邻居，谁都不依赖谁。

**② "把实现搬过来不用改类型声明"**

意思是：只要方法签名一致，你可以随时随地换一个实现类，**`service` 的注解一个字都不用改**。

```python
class MongoUserRepository:        # 完全另一个文件、另一个技术栈
    async def get(self, user_id: int) -> User | None: ...
    ...

service = UserService(MongoUserRepository())   # service.py 一行不改
```

这就是换 ORM、加缓存层、做读写分离时"只动 repository 层"的基础。

**③ 好处二 / 三，具体化**

- **测试零成本**：[tests/conftest.py](../tests/conftest.py) 里的 `InMemoryUserRepository` 不继承任何东西，直接塞给 `UserService`。如果接口是 ABC，假实现也必须继承它并 import 业务模块，测试就会被业务代码反向依赖。
- **第三方类型也能满足**：比如某个库的客户端碰巧有 `exists(user_id)` 方法，你的 `UserLookup` 协议就能直接接受它 —— 你没法让它去继承你的 ABC。

### 5. 运行时判断要加 `@runtime_checkable`

```python
isinstance(SqlUserRepository(session), UserRepository)   # 默认报错
```

因为 Protocol 默认只服务静态检查。确实需要运行时 isinstance，要：

```python
@runtime_checkable
class UserLookup(Protocol): ...
```

注意：`runtime_checkable` 只检查**方法是否存在**，不校验签名参数。

## 对应到本项目

| 位置 | 说明 |
|---|---|
| [users/repository.py](../app/features/users/repository.py) | `UserRepository(Protocol)` + `SqlUserRepository`（不继承） |
| [items/dependencies.py](../app/features/items/dependencies.py) | `-> UserLookup` 声明，实际塞 `SqlUserRepository` |
| [shared/user_lookup.py](../app/shared/user_lookup.py) | 跨领域协议，只有两个方法 |
| [tests/conftest.py](../tests/conftest.py) | `InMemoryUserRepository` 结构化满足协议 |

`SqlUserRepository` 同时满足两个协议：`UserRepository`（7 个方法）和 `UserLookup`（只需要 `exists`）—— 因为结构化子类型允许"能力超集"。

## 易错点

1. 以为 Protocol 会做运行时校验 —— 不会，运行时仍是纯鸭子类型。
2. 给 Protocol 加构造函数 (`__init__`) 想强制初始化 —— Protocol 描述的是能力，不是实现，`__init__` 一般不该出现在协议里。
3. 认为"不继承就没有约束" —— 有，只是约束点从"运行时报错"提前到了"编辑器/CI 报错"。