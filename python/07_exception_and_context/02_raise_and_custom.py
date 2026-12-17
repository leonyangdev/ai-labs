# ==============================================================================
# 主动抛出异常：raise、异常链 raise ... from ...、自定义异常
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 主动抛出 raise，以及异常链 raise ... from ...
# ------------------------------------------------------------------------------
print("=== 1. raise 与异常链 ===")


def set_age(age):
    if not isinstance(age, int):
        # 主动抛出：告诉调用方"你传错了"
        raise TypeError(f"age 必须是 int，实际是 {type(age).__name__}")
    if age < 0:
        raise ValueError(f"age 不能为负数: {age}")
    return age


try:
    set_age(-1)
except ValueError as e:
    print(f"捕获: {e}")


def load_config(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError as e:
        # raise ... from ...：保留原始异常，形成异常链，
        # traceback 里会显示 "The above exception was the direct cause of..."
        raise RuntimeError(f"配置文件加载失败: {path}") from e


try:
    load_config("missing.json")
except RuntimeError as e:
    print(f"捕获: {e}")
    print(f"原始异常: {type(e.__cause__).__name__}")


# ------------------------------------------------------------------------------
# 2. 自定义异常
# ------------------------------------------------------------------------------
# 约定：业务异常继承 Exception（不要继承 BaseException，那是给系统退出用的）
print("\n=== 2. 自定义异常 ===")


class AppError(Exception):
    """所有业务异常的基类，便于上层统一捕获"""


class ValidationError(AppError):
    """参数校验失败"""

    def __init__(self, field, message):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


def create_user(name):
    if not name.strip():
        raise ValidationError("name", "不能为空")
    return {"name": name}


try:
    create_user("  ")
except ValidationError as e:
    # 既能用统一基类捕获，也能拿到结构化字段
    print(f"校验失败 -> 字段={e.field}, 原因={e.message}")