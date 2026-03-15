"""
OpenAI LLM initialization and configuration.
"""

import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def _clear_invalid_ssl_env() -> None:
    """
    Remove SSL-related env vars if they point to non-existent files.

    Some environments leave stale cert paths in these variables, which causes
    httpx client initialization to fail before the app starts.
    """
    for var in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        value = os.getenv(var)
        if value and not os.path.exists(value):
            os.environ.pop(var, None)


_clear_invalid_ssl_env()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")

llm = ChatGroq(model="openai/gpt-oss-120b")
