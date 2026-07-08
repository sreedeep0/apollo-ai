from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from uuid import UUID

from apollo_ai_api.agents.roles import AgentRole


@dataclass(frozen=True)
class AgentContext:
    workspace_id: UUID
    objective: str
    inputs: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentResult:
    role: AgentRole
    summary: str
    artifacts: dict[str, str] = field(default_factory=dict)
    next_steps: list[str] = field(default_factory=list)


class BaseAgent(ABC):
    role: AgentRole
    display_name: str
    description: str

    @abstractmethod
    def run(self, context: AgentContext) -> AgentResult:
        """Execute the agent for a workspace objective."""
