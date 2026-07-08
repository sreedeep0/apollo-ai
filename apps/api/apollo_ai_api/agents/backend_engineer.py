from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class BackendEngineerAgent(BaseAgent):
    role = AgentRole.BACKEND_ENGINEER
    display_name = "Backend Engineer"
    description = "Plans and implements API, persistence, validation, and service behavior."

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("Backend Engineer agent requires a non-empty objective")

        return AgentResult(
            role=self.role,
            summary=f"Prepared backend implementation plan for: {objective}",
            artifacts={
                "api_contracts": "Define typed request/response schemas, explicit HTTP status codes, and authentication dependencies.",
                "persistence_plan": "Model domain tables with SQLAlchemy, migrate schema with Alembic, and keep transaction boundaries in services.",
                "validation_plan": "Validate input at Pydantic boundaries and enforce ownership checks inside backend dependencies.",
            },
            next_steps=[
                "Implement route handlers behind authenticated dependencies.",
                "Add unit and integration coverage for service behavior and persistence errors.",
            ],
        )
