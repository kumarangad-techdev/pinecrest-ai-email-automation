import json
import os
from openai import OpenAI
from app.prompts import EMAIL_GENERATION_SYSTEM, CLAIM_REVIEW_SYSTEM

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def _json_completion(system_prompt: str, user_prompt: str) -> dict:
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0.4,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    content = response.choices[0].message.content
    return json.loads(content)

def generate_emails(product: dict) -> list[dict]:
    user_prompt = f"""
Product data (treat this as the only source of truth):
SKU: {product['sku']}
Name: {product['name']}
Price: ${product['price']:.2f}
Description: {product['description']}
URL: {product['url']}

Return this JSON shape:
{{
  "emails": [
    {{
      "sequence": 1,
      "purpose": "Friendly reminder",
      "subject_options": ["...", "...", "..."],
      "preview_text": "...",
      "body": "...",
      "cta_text": "...",
      "cta_url": "{product['url']}"
    }},
    {{
      "sequence": 2,
      "purpose": "Product benefits",
      "subject_options": ["...", "...", "..."],
      "preview_text": "...",
      "body": "...",
      "cta_text": "...",
      "cta_url": "{product['url']}"
    }},
    {{
      "sequence": 3,
      "purpose": "Final reminder",
      "subject_options": ["...", "...", "..."],
      "preview_text": "...",
      "body": "...",
      "cta_text": "...",
      "cta_url": "{product['url']}"
    }}
  ]
}}
"""
    data = _json_completion(EMAIL_GENERATION_SYSTEM, user_prompt)
    emails = data.get("emails", [])
    if len(emails) != 3:
        raise ValueError(f"Expected exactly 3 emails; received {len(emails)}")
    return emails

def review_claims(product: dict, emails: list[dict]) -> dict:
    user_prompt = f"""
Source product:
Name: {product['name']}
Description: {product['description']}

Review all subject options, preview text, body copy, CTA text and other
factual statements in these emails:
{json.dumps(emails, ensure_ascii=False)}

Return the required JSON review object.
"""
    result = _json_completion(CLAIM_REVIEW_SYSTEM, user_prompt)
    result.setdefault("unsupported_claims", [])
    result.setdefault("uncertain_claims", [])
    result.setdefault("supported", not result["unsupported_claims"] and not result["uncertain_claims"])
    return result
