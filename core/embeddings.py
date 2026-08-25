from sentence_transformers import  SentenceTransformer
from loguru import logger

# Load open-source embedding model (downloads automatically on first run ~90MB)
logger.info("Loading sentence-transformer embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_incident_embedding (service_name : str, summary: str, description: str) -> list[float]:
    """
        Combines CI_Name (service_name), summary, and description into a single text representation
        and converts it into a 384-dimensional float vector.
        """

    text_to_embed = f"Service: {service_name} | Summary: {summary} | Description: {description}"
    # Generate embedding vector
    embedding = model.encode(text_to_embed,normalize_embeddings=True)

    return  embedding.tolist()
