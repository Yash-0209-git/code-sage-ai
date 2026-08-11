import os
import pytest
from backend.app.application.chat.schemas import ChatQueryRequest
from backend.app.application.chat.use_cases import ChatUseCases


@pytest.mark.asyncio
async def test_codebase_chat_use_case():
    use_cases = ChatUseCases()
    req = ChatQueryRequest(query="How does authentication work?")
    res = await use_cases.query_codebase(req)

    assert res.answer is not None
    assert len(res.answer) > 0
