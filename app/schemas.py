from pydantic import BaseModel, Field, HttpUrl
from typing import List, Literal, Optional

class Product(BaseModel):
    sku: str = Field(min_length=1)
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    description: str = Field(min_length=5)
    url: HttpUrl

class EmailDraft(BaseModel):
    sequence: Literal[1, 2, 3]
    purpose: str
    subject_options: List[str] = Field(min_length=3, max_length=3)
    preview_text: str
    body: str
    cta_text: str
    cta_url: str

class QAResult(BaseModel):
    status: Literal["PASS", "REVIEW", "FAIL"]
    issues: List[str]
    checks: dict

class CampaignResponse(BaseModel):
    product: Product
    emails: List[EmailDraft]
    qa: QAResult
    disclaimer: str
