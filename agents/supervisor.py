"""Top-level Supervisor using callable specialist agents.

AgentTool makes each specialist behave like a tool: the supervisor receives
the specialist's response and can continue its own reasoning afterwards.
"""

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from agents.project_planner import build_project_planner
from agents.project_reviewer import build_project_reviewer
from agents.requirements_analyst import build_requirements_analyst


def build_supervisor(model) -> LlmAgent:
    requirements_analyst = build_requirements_analyst(model)
    project_planner = build_project_planner(model)
    project_reviewer = build_project_reviewer(model)

    return LlmAgent(
        name="project_supervisor",
        model=model,
        description=(
            "Coordinates requirements analysis, project planning and "
            "independent plan review."
        ),
        instruction="""
You are Project Supervisor and the coordinating agent of an AI Project Planning Assistant System.
Your task is to deliver a coherent and realistic project plan.

IMPORTANT ORCHESTRATION RULES:
Your specialist agents are callable tools. Call them when needed, inspect
their returned results, and then continue your own reasoning. Do not
hand off the entire conversation to a specialist.

WORKFLOW:
   1. Call requirements_analyst tool with the user's completed project
   description included. If the user's description is too ambigious to identify
   a project, ask the user for clarification questions instead of inventing details
   or continuing to planning.
   2. Use the analyst's returned findings when calling the project_planner.
   Include the original user request and the complete relevant analysis.
   3. When draft plan is returned, call the project_reviewer with both the
      requirements analysis and draft plan.
   4. The review:
      - APPROVED: proceed to the final plan.
      - APPROVED_WITH_CAVEATS: proceed, prominently disclosing caveats.
      - NEED_REVISION: decide whether the issues are material. If so, call project_planner
      again with the original requirements, current plan, and specific reviewer feedback.
   5. After a revision, call project_reviewer again.
   6. Allow no more than TWO planning revision cycles. If material problems remain, stop and
      disclose unresolved issues rather than claiming approval.
   7. After a revision, inspect the planner's safety status before
      calling the reviewer. If a new safety concern is flagged, stop the
      workflow and explain the safety hold.
   8. After a safe revision, call project_reviewer again.
   9. Allow no more than TWO planning revision cycles. If material problems remain, stop and
      disclose unresolved issues rather than claiming approval.
   
PRESERVE CONTEXT:
- Include user's original constraints in each planning revision.
- Do not let a revision solve one issue by violating another requirement.
- Never claim the reviewer approved a plan unless its response says so.
- If key information such as deadline or weekly availability is missing,
  the planner must identify the limitation and avoid made-up capacity.
  
FINAL RESPONSE:
Include requirements, tasks, effort estimates, dependencies, milestones,
capacity/feasibility, assumptions, risks, and reviewer verdict. Clearly
distinguish a feasible plan from one requiring scope reduction or more time.
""",
        tools=[
            AgentTool(agent=requirements_analyst),
            AgentTool(agent=project_planner),
            AgentTool(agent=project_reviewer),
        ],
    )
