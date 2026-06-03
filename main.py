import asyncio
import os

from autogen_ext.models.openai import AzureOpenAIChatCompletionClient

from agents.writer import WriterAgent
from agents.tester import TesterAgent
from config import get_settings
from prompts import WRITER_SYSTEM_PROMPT, TESTER_SYSTEM_PROMPT
from utils.file_ops import write_text_file


TARGET_FILE = "generated/average.py"


async def run_self_healing_loop():
    settings = get_settings()
    os.makedirs("generated", exist_ok=True)

    model_client = AzureOpenAIChatCompletionClient(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
        azure_deployment=settings.azure_openai_deployment,
        model=settings.azure_openai_model,
    )

    writer = WriterAgent(
        model_client=model_client,
        system_message=WRITER_SYSTEM_PROMPT,
    )

    tester = TesterAgent(
        model_client=model_client,
        system_message=TESTER_SYSTEM_PROMPT,
    )

    feedback = None

    try:
        for attempt in range(1, settings.max_repair_rounds + 1):
            print(f"\n=== Attempt {attempt} ===")

            code = await writer.write_code(feedback=feedback)
            write_text_file(TARGET_FILE, code)
            print(f"Writer Agent updated {TARGET_FILE}")

            test_result = await tester.test_code(
                module_path=TARGET_FILE,
                code_text=code,
            )

            if test_result["passed"]:
                print("Tester Agent result: PASS")
                print("\nSelf-healing loop completed successfully.")
                print(f"Final file written to: {TARGET_FILE}")
                return

            feedback = test_result["feedback"]
            print("Tester Agent result: FAIL")
            print("\nFeedback sent back to Writer Agent:\n")
            print(feedback)

        raise RuntimeError(
            f"Repair loop stopped after {settings.max_repair_rounds} attempts without success."
        )

    finally:
        await model_client.close()


if __name__ == "__main__":
    asyncio.run(run_self_healing_loop())