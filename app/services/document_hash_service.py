import hashlib


def generate_content_hash(content: str) -> str:
    """
    Generate a SHA-256 hash for document content.
    """

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()