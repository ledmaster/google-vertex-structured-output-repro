"""Compare structured output through OpenRouter and Vertex AI directly."""

import argparse
import base64
import json
import os
from pathlib import Path
from typing import Literal
from urllib.request import Request, urlopen

from google import genai
from google.genai import types
from pydantic import BaseModel, ConfigDict

IMAGE_PATH = Path(__file__).with_name("PT-ADAVR-PAND13-1-7_m00050.jpg")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "google/gemini-3.6-flash"
VERTEX_MODEL = "gemini-3.6-flash"
PROMPT = (
    "Extract every parish record visible in this image. Keep each person in "
    "the corresponding schema field. Do not concatenate parents or "
    "grandparents into principal_name."
)

class Record(BaseModel):
    """A parish baptism record extracted from the supplied image."""

    model_config = ConfigDict(extra="forbid")

    type: Literal["baptism", "marriage", "death"]
    date: str | None
    place: str | None = None
    principal_name: str | None = None
    father_name: str | None = None
    mother_name: str | None = None
    paternal_grandfather_name: str | None = None
    paternal_grandmother_name: str | None = None
    maternal_grandfather_name: str | None = None
    maternal_grandmother_name: str | None = None


class Result(BaseModel):
    """All parish records visible in the supplied image."""

    model_config = ConfigDict(extra="forbid")

    records: list[Record]


def call_openrouter(model: str, provider: str, api_key: str) -> tuple[str, object]:
    """Call one OpenRouter Google backend with the Pydantic JSON schema."""

    image = base64.b64encode(IMAGE_PATH.read_bytes()).decode("ascii")
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image}"},
                    },
                ],
            }
        ],
        "reasoning": {"effort": "medium"},
        "provider": {"only": [provider], "require_parameters": True},
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "parish_records",
                "strict": True,
                "schema": Result.model_json_schema(),
            },
        },
    }
    request = Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(request, timeout=300) as response:
        envelope = json.load(response)
    return envelope["choices"][0]["message"]["content"], envelope.get("usage")


def call_vertex(
    model: str,
    project: str,
    location: str,
) -> tuple[str, object]:
    """Call Vertex AI directly with a Pydantic response schema."""

    client = genai.Client(
        vertexai=True,
        project=project,
        location=location,
        http_options=types.HttpOptions(api_version="v1"),
    )
    response = client.models.generate_content(
        model=model,
        contents=[
            PROMPT,
            types.Part.from_bytes(
                data=IMAGE_PATH.read_bytes(),
                mime_type="image/jpeg",
            ),
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Result,
            thinking_config=types.ThinkingConfig(thinking_level="MEDIUM"),
        ),
    )
    if response.text is None:
        raise ValueError("Vertex AI returned no text")
    return response.text, response.usage_metadata


def main() -> None:
    """Run and print the output from all three provider paths."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=os.getenv("GOOGLE_CLOUD_PROJECT"))
    parser.add_argument(
        "--location", default=os.getenv("GOOGLE_CLOUD_LOCATION", "global")
    )
    parser.add_argument("--openrouter-model", default=OPENROUTER_MODEL)
    parser.add_argument("--vertex-model", default=VERTEX_MODEL)
    args = parser.parse_args()
    if not args.project:
        parser.error("set GOOGLE_CLOUD_PROJECT or pass --project")
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        parser.error("set OPENROUTER_API_KEY")

    calls = (
        (
            "OpenRouter via Google AI Studio",
            lambda: call_openrouter(
                args.openrouter_model,
                "google-ai-studio",
                api_key,
            ),
        ),
        (
            "OpenRouter via Google Vertex",
            lambda: call_openrouter(
                args.openrouter_model,
                "google-vertex",
                api_key,
            ),
        ),
        (
            "Vertex AI direct",
            lambda: call_vertex(
                args.vertex_model,
                args.project,
                args.location,
            ),
        ),
    )
    for label, call in calls:
        print(f"\n{'=' * 20} {label} {'=' * 20}")
        try:
            output, usage = call()
            print(output)
            print(f"\nUsage: {usage}")
        except Exception as error:  # noqa: BLE001 - run the remaining provider paths
            print(f"ERROR: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
