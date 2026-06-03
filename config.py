import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Settings:
    azure_openai_api_key: str
    azure_openai_endpoint: str
    azure_openai_api_version: str
    azure_openai_deployment: str
    azure_openai_model: str
    max_repair_rounds: int = 6


def get_settings() -> Settings:
    load_dotenv()
    # Support alternate env var names used in some setups
    api_key = os.getenv("AZURE_OPENAI_API_KEY", os.getenv("AZURE_OPENAI_KEY", "")).strip()
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", os.getenv("AZURE_OPENAI_ENDPOINT_URL", "")).strip()
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "").strip()
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "")).strip()
    model = os.getenv("AZURE_OPENAI_MODEL", "").strip()

    # If model not provided, default to deployment name (common in Azure setups)
    if not model and deployment:
        model = deployment

    settings = Settings(
        azure_openai_api_key=api_key,
        azure_openai_endpoint=endpoint,
        azure_openai_api_version=api_version,
        azure_openai_deployment=deployment,
        azure_openai_model=model,
        max_repair_rounds=int(os.getenv("MAX_REPAIR_ROUNDS", "6")),
    )


    missing = [
        key for key, value in {
            "AZURE_OPENAI_API_KEY": settings.azure_openai_api_key,
            "AZURE_OPENAI_ENDPOINT": settings.azure_openai_endpoint,
            "AZURE_OPENAI_API_VERSION": settings.azure_openai_api_version,
            "AZURE_OPENAI_DEPLOYMENT": settings.azure_openai_deployment,
            "AZURE_OPENAI_MODEL": settings.azure_openai_model,
        }.items() if not value
    ]

    if missing:
        raise ValueError(
            "Missing required environment variables in .env: "
            + ", ".join(missing)
        )

    return settings