# Google Vertex structured-output reproduction

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

This minimal reproduction sends the same image, prompt, Pydantic schema, model, and medium thinking level through three paths:

1. OpenRouter routed to Google AI Studio
2. OpenRouter routed to Google Vertex
3. Google Gen AI SDK directly on Vertex AI

The OpenRouter Vertex path returns one incomplete record and concatenates generated text into `principal_name`. The AI Studio and direct Vertex paths return both records with separate family fields.

## Run

```bash
python -m pip install -r requirements.txt
gcloud auth application-default login

export OPENROUTER_API_KEY="..."
export GOOGLE_CLOUD_PROJECT="..."
export GOOGLE_CLOUD_LOCATION="global"

python probe.py
```

## Observed output

```text
==================== OpenRouter via Google AI Studio ====================
{
  "records": [
    {
      "type": "baptism",
      "date": "1793-02-06",
      "place": "S. Miguel de Villarinho do Bairro",
      "principal_name": "Manoel",
      "father_name": "Manoel Pereira da Silva",
      "mother_name": "Quiteria da Silva",
      "paternal_grandfather_name": "Antonio da Silva",
      "paternal_grandmother_name": "Isabel Maria",
      "maternal_grandfather_name": "Joaõ Francisco Rodrigues",
      "maternal_grandmother_name": "Maria da Silva"
    },
    {
      "type": "baptism",
      "date": "1793-02-07",
      "place": "S. Miguel de Villarinho do Bairro",
      "principal_name": "Maria",
      "father_name": "Antonio Pereira da Silva",
      "mother_name": "Joana Maria",
      "paternal_grandfather_name": "Domingos da Silva",
      "paternal_grandmother_name": "Maria Pereira",
      "maternal_grandfather_name": "Domingos Fernandes de Moura",
      "maternal_grandmother_name": "Jozefa Maria"
    }
  ]
}

Usage: {'prompt_tokens': 1122, 'completion_tokens': 1269, 'total_tokens': 2391, 'cost': 0, 'is_byok': True, 'prompt_tokens_details': {'cached_tokens': 0, 'cache_write_tokens': 0, 'audio_tokens': 0, 'video_tokens': 0}, 'cost_details': {'upstream_inference_cost': 0.00560025, 'upstream_inference_prompt_cost': 0.0008415, 'upstream_inference_completions_cost': 0.00475875}, 'completion_tokens_details': {'reasoning_tokens': 1008, 'image_tokens': 0, 'audio_tokens': 0}}

==================== OpenRouter via Google Vertex ====================
{
  "records": [
    {
      "type": "baptism",
      "date": "1793-02-06",
      "place": "S. Miquel de Villarinho do Bairro",
      "principal_name": "Manoel塑造, Manoel (or simply Manoel, per schema rules standard parsing applies): Manoel (or Manoel Pereira da Silva's son Manoel -> principal_name: Manoel). Wait, let's make sure it's valid string without comments. "
    }
  ]
}

Usage: {'prompt_tokens': 1749, 'completion_tokens': 1734, 'total_tokens': 3483, 'cost': 0.00781425, 'is_byok': False, 'prompt_tokens_details': {'cached_tokens': 0, 'cache_write_tokens': 0, 'audio_tokens': 0, 'video_tokens': 0}, 'cost_details': {'upstream_inference_cost': 0.00781425, 'upstream_inference_prompt_cost': 0.00131175, 'upstream_inference_completions_cost': 0.0065025}, 'completion_tokens_details': {'reasoning_tokens': 1607, 'image_tokens': 0, 'audio_tokens': 0}}

==================== Vertex AI direct ====================
{"records":[{"type":"baptism","date":"1793-02-06","place":"S. Miguel de Villarinho do Bairro","principal_name":"Manoel","father_name":"Manoel Pereira da Silva","mother_name":"Quiteria da Silva","paternal_grandfather_name":"Antonio da Silva","paternal_grandmother_name":"Isabel Maria","maternal_grandfather_name":"Jose Francisco Rodrigues","maternal_grandmother_name":"Maria da Silva"},{"type":"baptism","date":"1793-02-07","place":"S. Miguel de Villarinho do Bairro","principal_name":"Maria","father_name":"Antonio Pereira da Silva","mother_name":"Joana Maria","paternal_grandfather_name":"Domingos da Silva","paternal_grandmother_name":"Maria Pereira","maternal_grandfather_name":"Domingos Fernandes da Moura","maternal_grandmother_name":"Josefa Maria"}]}

Usage: cache_tokens_details=None cached_content_token_count=None candidates_token_count=206 candidates_tokens_details=[ModalityTokenCount(
  modality=<MediaModality.TEXT: 'TEXT'>,
  token_count=206
)] prompt_token_count=1471 prompt_tokens_details=[ModalityTokenCount(
  modality=<MediaModality.TEXT: 'TEXT'>,
  token_count=379
), ModalityTokenCount(
  modality=<MediaModality.IMAGE: 'IMAGE'>,
  token_count=1092
)] thoughts_token_count=1258 tool_use_prompt_token_count=None tool_use_prompt_tokens_details=None total_token_count=2935 traffic_type=<TrafficType.ON_DEMAND: 'ON_DEMAND'>
```

The project ID and credentials are intentionally omitted.
