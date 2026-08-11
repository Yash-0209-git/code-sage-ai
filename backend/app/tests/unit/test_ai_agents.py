import pytest
from backend.app.ai_agents.architect.architect_agent import ArchitectAgent
from backend.app.ai_agents.security.security_agent import SecurityAgent
from backend.app.infrastructure.llm.client import LLMClient
from backend.app.review_engine.orchestrator.agent_orchestrator import AgentReviewOrchestrator


@pytest.mark.asyncio
async def test_llm_client_and_individual_agent():
    llm = LLMClient()
    sec_agent = SecurityAgent(llm)
    arch_agent = ArchitectAgent(llm)

    sec_res = await sec_agent.analyze("def test(): pass")
    assert sec_res["agent_name"] == "Security Auditor"
    assert len(sec_res["analysis"]) > 0

    arch_res = await arch_agent.analyze("class Service: pass")
    assert arch_res["agent_name"] == "Software Architect"
    assert len(arch_res["analysis"]) > 0


@pytest.mark.asyncio
async def test_multi_agent_review_orchestrator():
    orchestrator = AgentReviewOrchestrator()
    code = """
import os

class OrderProcessor:
    def process(self, order_id):
        os.system("echo Processing " + order_id)
"""
    result = await orchestrator.execute_multi_agent_review(code)

    assert "summary" in result
    assert len(result["agent_reports"]) == 5  # Planner + Architect + Security + Reviewer + DocAgent
