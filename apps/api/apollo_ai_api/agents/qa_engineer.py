from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class QAEngineerAgent(BaseAgent):
    role = AgentRole.QA_ENGINEER
    display_name = "QA Engineer"
    description = "Defines test strategy, regression coverage, and release readiness criteria."

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("QA Engineer agent requires a non-empty objective")

        return AgentResult(
            role=self.role,
            summary=f"Prepared QA strategy for: {objective}",
            artifacts={
                "unit_tests": "Cover pure services, validation rules, auth edge cases, and agent registry behavior.",
                "integration_tests": "Exercise API routes with database state, authentication, and error responses.",
                "release_criteria": "No failing checks, migrations apply cleanly, critical workflows have positive and negative coverage.",
            },
            next_steps=[
                "Map acceptance criteria to automated tests.",
                "Add regression cases for every production defect found during review.",
            ],
        )
