import os
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from app.schemas import Product, CampaignResponse, EmailDraft, QAResult
from app.ai_generator import generate_emails, review_claims
from app.qa_engine import run_qa

load_dotenv()
app = FastAPI(
    title="Pinecrest AI Email Automation API",
    version="1.0.0",
    description="Generate browse-abandonment emails and run automated QA."
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "pinecrest-ai-email-automation"}

@app.post("/generate", response_model=CampaignResponse)
def generate_campaign(product: Product):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not configured.")

    product_data = product.model_dump(mode="json")
    try:
        emails_data = generate_emails(product_data)
        claim_review = review_claims(product_data, emails_data)
        qa_data = run_qa(product_data, emails_data, claim_review)

        emails = [EmailDraft(**item) for item in emails_data]
        return CampaignResponse(
            product=product,
            emails=emails,
            qa=QAResult(**qa_data),
            disclaimer=(
                "AI-generated draft. Human approval is required before sending. "
                "The supplied example URLs use the reserved .example domain."
            )
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Generation failed: {str(exc)}")
