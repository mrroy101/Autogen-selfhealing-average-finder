from autogen_agentchat.agents import AssistantAgent
from utils.validator import validate_average_module


class TesterAgent:
    def __init__(self, model_client, system_message: str):
        self.agent = AssistantAgent(
            name="tester_agent",
            model_client=model_client,
            system_message=system_message,
        )

    async def test_code(self, module_path: str, code_text: str) -> dict:
        validation_result = await validate_average_module(module_path)

        if validation_result["passed"]:
            return {
                "passed": True,
                "feedback": "PASS",
                "details": validation_result,
            }

        task = f"""
The local async validator tested the Python code below.

Code under test:
{code_text}

Validation failures:
{chr(10).join(f"- {item}" for item in validation_result["errors"])}

Produce concise feedback for the Writer Agent.
If the code passed, return PASS.
Otherwise use this format exactly:

FAIL
Issues:
- ...
Likely cause:
- ...
Fix guidance:
- ...
"""

        result = await self.agent.run(task=task)
        feedback = result.messages[-1].content.strip()

        return {
            "passed": False,
            "feedback": feedback,
            "details": validation_result,
        }