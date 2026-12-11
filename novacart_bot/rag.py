import chromadb
from llama_index.core import Settings, VectorStoreIndex
from llama_index.embeddings.fastembed import FastEmbedEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

from novacart_bot.config import CHROMA_PATH, COLLECTION_NAME, EMBED_MODEL


def build_retriever():
    """Load the ChromaDB-backed LlamaIndex retriever once at startup."""
    Settings.embed_model = FastEmbedEmbedding(model_name=EMBED_MODEL)
    collection = chromadb.PersistentClient(path=CHROMA_PATH).get_collection(COLLECTION_NAME)
    index = VectorStoreIndex.from_vector_store(ChromaVectorStore(chroma_collection=collection))
    return index.as_retriever(similarity_top_k=2)


retriever = build_retriever()
