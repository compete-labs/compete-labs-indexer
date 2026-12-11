import logging
import httpx
from app.configs import settings

logger = logging.getLogger(__name__)


async def check_ipfs_health(timeout: float = 3.0) -> bool:
    base_url = (settings.ipfs_base_url or "http://localhost:8003").rstrip("/")
    health_url = f"{base_url}/"

    async with httpx.AsyncClient() as client:
        try:
            res = await client.get(health_url, timeout=timeout)
            if res.status_code in (200, 404, 405):
                logger.info(
                    f"IPFS health check passed via {health_url} (status: {res.status_code})"
                )
                return True
        except Exception as e:
            logger.debug(f"IPFS health check attempt to {health_url} failed: {e}")

    logger.warning(
        f"IPFS health check failed: {health_url} did not respond."
    )
    return False
