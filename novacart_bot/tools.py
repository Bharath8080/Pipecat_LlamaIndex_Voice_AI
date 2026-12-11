import asyncio

from pipecat.services.llm_service import FunctionCallParams

from novacart_bot.rag import retriever


async def search_docs(params: FunctionCallParams, query: str):
    """Search NovaCart return, refund, warranty, shipping, and customer support policies."""
    results = await asyncio.to_thread(retriever.retrieve, query)
    text = "\n\n".join(r.get_content() for r in results)
    await params.result_callback(text)
