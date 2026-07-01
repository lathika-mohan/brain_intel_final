import os

QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
QDRANT_GRPC_PORT = int(os.getenv("QDRANT_GRPC_PORT", "6334"))
QDRANT_URL = os.getenv("QDRANT_URL", f"http://{QDRANT_HOST}:{QDRANT_PORT}")

def get_qdrant_config():
    return {
        "url": QDRANT_URL,
        "host": QDRANT_HOST,
        "port": QDRANT_PORT,
        "grpc_port": QDRANT_GRPC_PORT
    }
