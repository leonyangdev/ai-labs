"""03 企业级分层示例应用包。

依赖方向（单向，禁止反向）：
    router → service → repository → models
                ↓           ↓
             schemas      database(Base)
"""