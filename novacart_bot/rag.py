import asyncio

import chromadb
from llama_index.core import Settings, VectorStoreIndex
from llama_index.embeddings.fastembed import FastEmbedEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
from pipecat.frames.frames import LLMContextFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from novacart_bot.config import CHROMA_PATH, COLLECTION_NAME, EMBED_MODEL


def build_retriever():
    """Load the ChromaDB-backed LlamaIndex retriever once at startup."""
    Settings.embed_model = FastEmbedEmbedding(model_name=EMBED_MODEL)
    collection = chromadb.PersistentClient(path=CHROMA_PATH).get_collection(COLLECTION_NAME)
    index = VectorStoreIndex.from_vector_store(ChromaVectorStore(chroma_collection=collection))
    return index.as_retriever(similarity_top_k=2)


retriever = build_retriever()


class DirectRAGProcessor(FrameProcessor):
    """Fetch policy docs for the latest user message before calling the LLM."""

    async def process_frame(self, frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame):
            msgs = frame.context.get_messages()
            if msgs and msgs[-1]["role"] == "user":
                results = await asyncio.to_thread(retriever.retrieve, msgs[-1]["content"])
                docs = "\n\n".join(r.get_content() for r in results)
                if getattr(self, "_rag_msg", None) in msgs:
                    msgs.remove(self._rag_msg)
                self._rag_msg = {"role": "developer", "content": f"Relevant NovaCart policy:\n{docs}"}
                msgs.insert(-1, self._rag_msg)
        await self.push_frame(frame, direction)
