"""
API client for communicating with backend services.
"""

import logging
import os

import requests

logger = logging.getLogger(__name__)

PYTHON_BASE_URL = os.getenv("PYTHON_BASE_URL", "http://127.0.0.1:8000")
CONNECT_TIMEOUT = float(os.getenv("API_CONNECT_TIMEOUT_SECONDS", "10"))
READ_TIMEOUT = float(os.getenv("API_READ_TIMEOUT_SECONDS", "120"))


def query_backend(query: str, session_id: str) -> str:
    """
    Send a query to the RAG backend.

    Args:
        query: The user's query text.
        session_id: Session identifier for tracking conversation.

    Returns:
        Response text from the backend or error message.
    """
    url = f"{PYTHON_BASE_URL}/rag/query"

    try:
        response = requests.post(
            url,
            json={"query": query, "session_id": session_id},
            allow_redirects=False,
            timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
        )

        if response.status_code == 200:
            return response.json()["result"]["content"]

        return f"Error: {response.status_code} - {response.text}"
    except requests.RequestException as e:
        logger.exception("Query backend request failed: %s", e)
        return f"Error: unable to reach backend at {PYTHON_BASE_URL}"


def document_upload_rag(file, description: str) -> bool:
    """
    Upload a document to the RAG system.

    Args:
        file: File object to upload.
        description: Description of the document.

    Returns:
        True if upload succeeds, False otherwise.
    """
    headers = {
        "X-Description": description
    }
    url = f"{PYTHON_BASE_URL}/rag/documents/upload"

    if file:
        files = {"file": (file.name, file, file.type)}
        try:
            response = requests.post(
                url,
                files=files,
                headers=headers,
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT)
            )

            if response.status_code == 200:
                return True
        except requests.RequestException as e:
            logger.exception("Document upload request failed: %s", e)
            return False

    return False
