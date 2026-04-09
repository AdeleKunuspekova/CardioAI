import logging
import sys
from datetime import datetime
from typing import Any


def setup_logging() -> logging.Logger:
    """Configure logging for the application"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('backend.log')
        ]
    )
    return logging.getLogger(__name__)


def make_json_serializable(obj: Any) -> Any:
    """
    Convert non-JSON-serializable objects to JSON-safe types.
    Handles: datetime, Timestamp, numpy types, pandas types
    """
    if obj is None:
        return None

    if isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}

    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(v) for v in obj]

    # Handle datetime and Timestamp
    elif hasattr(obj, "isoformat"):
        return obj.isoformat()

    # Handle numpy/pandas numeric types
    elif hasattr(obj, "item"):
        return obj.item()

    # Handle numpy arrays
    elif hasattr(obj, "tolist"):
        return obj.tolist()

    # Handle sets
    elif isinstance(obj, set):
        return list(obj)

    # Already serializable
    elif isinstance(obj, (str, int, float, bool)):
        return obj

    # Fallback: convert to string
    else:
        try:
            return str(obj)
        except Exception:
            return None
