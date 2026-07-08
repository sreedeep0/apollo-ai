from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class ArchitectAgent(BaseAgent):
    role = AgentRole.ARCHITECT
    display_name = "Architect"
    description = "Defines system boundaries, data flow, and operational design constraints."

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("Architect agent requires a non-empty objective")

        return AgentResult(
            role=self.role,
            summary=f"Designed system approach for: {objective}",
            artifacts={
                "service_boundaries": "Frontend owns interaction state; API owns auth, persistence, and orchestration; PostgreSQL is the system of record.",
                "data_flow": "Client submits workspace intent to REST API; API persists runs and emits log events; clients observe live progress over WebSockets.",
                "quality_attributes": "Prioritize explicit contracts, idempotent orchestration, audit-ready logs, and deployable local infrastructure.",
            },
            next_steps=[
                "Confirm REST and WebSocket contracts with backend and frontend roles.",
                "Validate schema impact before implementation begins.",
            ],
        )
