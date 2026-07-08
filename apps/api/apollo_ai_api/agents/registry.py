from apollo_ai_api.agents.base import BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[AgentRole, BaseAgent] = {}

    def register(self, agent: BaseAgent) -> None:
        self._agents[agent.role] = agent

    def get(self, role: AgentRole) -> BaseAgent:
        return self._agents[role]

    def list(self) -> list[BaseAgent]:
        return list(self._agents.values())


agent_registry = AgentRegistry()
