"""创建 03 示例专用的数据库（默认 enterprise_demo）。

用法（务必在 03_enterprise_api 目录下执行）：
    cd fastapi_demo/03_enterprise_api
    uv run python -m scripts.create_db
"""
import asyncio

import aiomysql

from app.core.config import get_settings


async def main() -> None:
    settings = get_settings()
    db_name = settings.demo03_db_name

    conn = await aiomysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        async with conn.cursor() as cur:
            await cur.execute("SHOW DATABASES LIKE %s", (db_name,))
            if await cur.fetchone():
                print(f"数据库已存在: {db_name}")
                return
            await cur.execute(
                f"CREATE DATABASE `{db_name}` "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            print(f"数据库已创建: {db_name}")
    finally:
        conn.close()


if __name__ == "__main__":
    asyncio.run(main())