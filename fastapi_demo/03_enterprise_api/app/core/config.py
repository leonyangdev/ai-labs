"""集中配置：所有环境变量只在这里读取一次，其余模块一律从 Settings 取。

对比 02 示例里散落各处的 os.getenv，这里的好处是：
  1. 类型安全（pydantic 会校验 db_port 是不是整数）
  2. 有默认值、有文档、IDE 能补全
  3. 测试时可以直接 Settings(db_password="xxx") 覆盖，不用改进程环境变量
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 03_enterprise_api/app/core/config.py → parents[4] = ai-labs 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # .env 里有别的服务的变量时忽略掉，不报错
    )

    app_name: str = "Enterprise FastAPI Demo (03)"
    debug: bool = True

    # 演示用的极简鉴权：真实项目请换成 OAuth2 / JWT
    api_key: str = "demo-key"

    # 数据库：DB_HOST / DB_PORT / DB_USER / DB_PASSWORD 复用根目录 .env
    # 库名单独用 DEMO03_DB_NAME，避免和 02 示例的 fastapi_demo 库互相干扰
    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    demo03_db_name: str = "enterprise_demo"

    @property
    def database_url(self) -> str:
        return (
            f"mysql+aiomysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.demo03_db_name}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    """lru_cache 保证全局只解析一次配置；测试里可用 get_settings.cache_clear() 重置"""
    return Settings()