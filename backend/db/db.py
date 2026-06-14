import weaviate
from weaviate.classes.init import Auth

import os
import logging


logger = logging.getLogger(__name__)

# ======================================================
# CONNECTION CONFIQ
# ======================================================
def connect_db():
    weaviate_url = os.getenv("WEAVIATE_URL")
    if not weaviate_url:
        raise ValueError("WEAVIATE_URL not found")

    weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
    if not weaviate_api_key:
        raise ValueError("WEAVIATE_API_KEY not found")
    
    
    # Connect to Weaviate Cloud
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=weaviate_url,
        auth_credentials=Auth.api_key(weaviate_api_key),
    )

    if not client.is_ready():
        client.close()
        raise RuntimeError("FAILED TO CONNECT TO DB")
    logger.info("CONNECTED TO DB")
    return client
      