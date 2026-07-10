from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class SecurityEngineerAgent(BaseAgent):
    role = AgentRole.SECURITY_ENGINEER
    display_name = "Security Engineer"
    description = "Reviews threat models, authorization, secrets handling, and secure deployment posture."

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("Security Engineer agent requires a non-empty objective")

        return AgentResult(
            role=self.role,
            summary=f"Prepared security review for: {objective}",
            artifacts={
                "threat_model": "Review spoofing, privilege escalation, tenant data exposure, log leakage, and supply-chain risk.",
                "authz_checks": "Require authenticated ownership checks for workspace, run, log, and agent execution resources.",
                "secure_defaults": "Use strong JWT secrets, short token lifetimes, non-root containers, CORS allowlists, and secret-backed configuration.",
            },
            next_steps=[
                "Add negative authorization tests for every protected route.",
                "Review Docker and CI configuration for secret exposure before deployment.",
            ],
        )
