from autogen_agentchat.agents import AssistantAgent
from utils.file_ops import extract_python_code


class WriterAgent:
    def __init__(self, model_client, system_message: str):
        self.agent = AssistantAgent(
            name="writer_agent",
            model_client=model_client,
            system_message=system_message,
        )

    async def write_code(self, feedback: str | None = None) -> str:
        if feedback:
            task = f"""
Update generated/average.py based on the tester feedback below.

Tester feedback:
{feedback}

Return only the full Python source code for generated/average.py.
"""
        else:
            task = """
Create generated/average.py.

Requirements:
- Define calculate_average(numbers)
- Validate input carefully
- Raise:
  - TypeError for non-list input
  - ValueError for empty list
  - TypeError for non-numeric items
  - TypeError for booleans
- Return the arithmetic mean
- Return only the Python source code
"""

        result = await self.agent.run(task=task)
        content = result.messages[-1].content
        return extract_python_code(content)