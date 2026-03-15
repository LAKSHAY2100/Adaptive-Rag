"""
MySQL client initialization and schema setup.
"""

import os

import aiomysql
from dotenv import load_dotenv

load_dotenv()

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DB = os.getenv("MYSQL_DB", "adaptive_rag")
MYSQL_MIN_POOL_SIZE = int(os.getenv("MYSQL_MIN_POOL_SIZE", "1"))
MYSQL_MAX_POOL_SIZE = int(os.getenv("MYSQL_MAX_POOL_SIZE", "10"))

_pool = None
_schema_ready = False


def _escape_identifier(identifier: str) -> str:
    """Escape MySQL identifier for safe interpolation in DDL."""
    return identifier.replace("`", "``")


async def _ensure_database_exists() -> None:
    """Create target database if missing."""
    db_name = _escape_identifier(MYSQL_DB)
    conn = await aiomysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        autocommit=True,
        charset="utf8mb4",
    )
    try:
        async with conn.cursor() as cur:
            await cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        conn.close()


async def get_pool():
    """Create or return the shared aiomysql pool."""
    global _pool

    if _pool is None:
        await _ensure_database_exists()
        _pool = await aiomysql.create_pool(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            db=MYSQL_DB,
            autocommit=True,
            minsize=MYSQL_MIN_POOL_SIZE,
            maxsize=MYSQL_MAX_POOL_SIZE,
            charset="utf8mb4",
        )
    return _pool


async def ensure_schema():
    """Ensure required database tables exist."""
    global _schema_ready
    if _schema_ready:
        return

    pool = await get_pool()
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_history (
                    id BIGINT PRIMARY KEY AUTO_INCREMENT,
                    session_id VARCHAR(255) NOT NULL,
                    msg_type VARCHAR(50) NOT NULL,
                    content LONGTEXT NOT NULL,
                    additional_kwargs JSON NULL,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_chat_session_time (session_id, created_at, id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """
            )

    _schema_ready = True
