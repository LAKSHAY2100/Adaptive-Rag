"""
Chat history storage using MySQL backend.
"""

import json
from typing import List

import aiomysql
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, messages_from_dict

from src.db.mysql_client import ensure_schema, get_pool


class MySQLChatMessageHistory(BaseChatMessageHistory):
    """Chat history backed by MySQL."""

    def __init__(self, session_id: str):
        self.session_id = session_id

    async def add_message(self, message: BaseMessage) -> None:
        """Save a message to MySQL."""
        await ensure_schema()
        pool = await get_pool()
        payload = json.dumps(message.additional_kwargs or {}, ensure_ascii=False)

        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO chat_history (session_id, msg_type, content, additional_kwargs)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (self.session_id, message.type, message.content, payload),
                )

    async def get_messages(self) -> List[BaseMessage]:
        """Load all messages for a session from MySQL."""
        await ensure_schema()
        pool = await get_pool()

        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT msg_type, content, additional_kwargs
                    FROM chat_history
                    WHERE session_id = %s
                    ORDER BY created_at ASC, id ASC
                    LIMIT 1000
                    """,
                    (self.session_id,),
                )
                rows = await cur.fetchall()

        serialized = []
        for row in rows:
            kwargs = row.get("additional_kwargs") or {}
            if isinstance(kwargs, str):
                try:
                    kwargs = json.loads(kwargs)
                except json.JSONDecodeError:
                    kwargs = {}

            serialized.append(
                {
                    "type": row["msg_type"],
                    "data": {
                        "content": row["content"],
                        "additional_kwargs": kwargs,
                    },
                }
            )

        return messages_from_dict(serialized)

    async def clear(self) -> None:
        """Delete all messages for a session."""
        await ensure_schema()
        pool = await get_pool()

        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM chat_history WHERE session_id = %s",
                    (self.session_id,),
                )


class ChatHistory:
    """Factory for MySQL-backed chat history."""

    @classmethod
    def get_session_history(
        cls,
        session_id: str,
        config: dict = None,
    ) -> MySQLChatMessageHistory:
        return MySQLChatMessageHistory(session_id)
