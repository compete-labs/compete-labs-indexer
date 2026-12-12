import time
from datetime import datetime
from typing import Optional, Union
import ulid


def _ulid_from_timestamp(timestamp) -> str:
    """Build a ULID from a timestamp across python-ulid 1.x and 2.x."""
    if hasattr(ulid, "from_timestamp"):
        return str(ulid.from_timestamp(timestamp))
    return str(ulid.ULID.from_timestamp(timestamp))


def generate_ulid(
    timestamp: Optional[
        Union[int, float, str, bytes, bytearray, memoryview, datetime]
    ] = None,
) -> str:
    if timestamp is None:
        timestamp = time.time()
    return _ulid_from_timestamp(timestamp)
