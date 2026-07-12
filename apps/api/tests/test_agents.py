"""Tests for agent execution logic.

Each agent is tested as a pure unit — no database, no HTTP.
"""

from uuid import uuid4

import pytest

from apollo_ai_api.agents import (
    AgentContext,
    AgentResult,
    ArchitectAgent,
    BackendEngineerAgent,
    DevOpsEngineerAgent,
    FrontendEngineerAgent,
    ProductManagerAgent,
    QAEngineerAgent,
    SecurityEngineerAgent,
    agent_registry,
)
from apollo_ai_api.agents.roles import AgentRole

# ── Fixtures ─────────────────────────────────────────────────────────────────


@pytest.fixture
def context() -> AgentContext:
    return AgentContext(
        workspace_id=uuid4(),
        objective="Implement user authentication workflow",
    )


@pytest.fixture
def empty_objective_context() -> AgentContext:
    return AgentContext(
        workspace_id=uuid4(),
        objective="",
    )


# ── Agent registry ───────────────────────────────────────────────────────────


class TestAgentRegistry:
    def test_all_roles_registered(self) -> None:
        agents = agent_registry.list()
        roles = {a.role for a in agents}
        assert roles == set(AgentRole)

    def test_get_returns_correct_agent(self) -> None:
        agent = agent_registry.get(AgentRole.PRODUCT_MANAGER)
        assert agent.role == AgentRole.PRODUCT_MANAGER
        assert agent.display_name == "Product Manager"


# ── Product Manager ──────────────────────────────────────────────────────────


class TestProductManagerAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = ProductManagerAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.PRODUCT_MANAGER
        assert "authentication" in result.summary.lower()
        assert "acceptance_criteria" in result.artifacts
        assert len(result.next_steps) > 0

    def test_run_raises_on_empty_objective(self, empty_objective_context: AgentContext) -> None:
        agent = ProductManagerAgent()
        with pytest.raises(ValueError, match="non-empty"):
            agent.run(empty_objective_context)


# ── Architect ────────────────────────────────────────────────────────────────


class TestArchitectAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = ArchitectAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.ARCHITECT
        assert "service_boundaries" in result.artifacts
        assert "data_flow" in result.artifacts
        assert "quality_attributes" in result.artifacts

    def test_run_raises_on_empty_objective(self, empty_objective_context: AgentContext) -> None:
        agent = ArchitectAgent()
        with pytest.raises(ValueError, match="non-empty"):
            agent.run(empty_objective_context)


# ── Backend Engineer ─────────────────────────────────────────────────────────


class TestBackendEngineerAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = BackendEngineerAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.BACKEND_ENGINEER
        assert "api_contracts" in result.artifacts

    def test_run_raises_on_empty_objective(self, empty_objective_context: AgentContext) -> None:
        agent = BackendEngineerAgent()
        with pytest.raises(ValueError, match="non-empty"):
            agent.run(empty_objective_context)


# ── Frontend Engineer ────────────────────────────────────────────────────────


class TestFrontendEngineerAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = FrontendEngineerAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.FRONTEND_ENGINEER
        assert len(result.artifacts) > 0


# ── QA Engineer ──────────────────────────────────────────────────────────────


class TestQAEngineerAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = QAEngineerAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.QA_ENGINEER
        assert len(result.artifacts) > 0
        assert len(result.next_steps) > 0


# ── Security Engineer ────────────────────────────────────────────────────────


class TestSecurityEngineerAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = SecurityEngineerAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.SECURITY_ENGINEER
        assert len(result.artifacts) > 0
        assert len(result.next_steps) > 0


# ── DevOps Engineer ──────────────────────────────────────────────────────────


class TestDevOpsEngineerAgent:
    def test_run_returns_result(self, context: AgentContext) -> None:
        agent = DevOpsEngineerAgent()
        result = agent.run(context)

        assert isinstance(result, AgentResult)
        assert result.role == AgentRole.DEVOPS_ENGINEER
        assert len(result.artifacts) > 0
        assert len(result.next_steps) > 0
