"""创建数据库（如果不存在）。表结构由 main.py 启动时的 create_all 负责。

用法：
    uv run python -m fastapi_demo.02_sqlalchemy_async.create_db

连接参数统一从 database.py 读取（因此也会自动加载项目根目录的 .env）
"""
import asyncio

import aiomysql

from .database import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER


async def main() -> None:
    # 注意：这里先不指定 db，连上 MySQL 后再 CREATE DATABASE
    conn = await aiomysql.connect(
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        async with conn.cursor() as cur:
            await cur.execute("SHOW DATABASES LIKE %s", (DB_NAME,))
            if await cur.fetchone():
                print(f"数据库已存在: {DB_NAME}")
            else:
                # 演示用：库名来自环境变量，用反引号包住避免特殊字符问题
                await cur.execute(
                    f"CREATE DATABASE `{DB_NAME}` "
                    "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
                print(f"数据库已创建: {DB_NAME}")
    finally:
        conn.close()


if __name__ == "__main__":
    asyncio.run(main())