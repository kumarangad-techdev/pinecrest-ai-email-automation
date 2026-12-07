import re
from urllib.parse import urlparse

PRICE_PATTERN = re.compile(r"\$\s*([0-9,]+(?:\.[0-9]{1,2})?)")

def run_qa(product: dict, emails: list[dict], claim_review: dict) -> dict:
    issues = []
    checks = {
        "email_count": len(emails) == 3,
        "subject_options": True,
        "preview_text": True,
        "cta_links": True,
        "price_accuracy": True,
        "claim_review": True,
    }

    if len(emails) != 3:
        issues.append(f"Expected 3 emails, found {len(emails)}.")

    expected_url = str(product["url"]).rstrip("/")
    expected_price = round(float(product["price"]), 2)

    for index, email in enumerate(emails, start=1):
        subjects = email.get("subject_options") or []
        if len(subjects) != 3 or any(not str(s).strip() for s in subjects):
            checks["subject_options"] = False
            issues.append(f"Email {index}: must contain exactly 3 non-empty subject options.")

        if not str(email.get("preview_text", "")).strip():
            checks["preview_text"] = False
            issues.append(f"Email {index}: preview text is missing.")

        cta_url = str(email.get("cta_url", "")).rstrip("/")
        body = str(email.get("body", ""))
        if not cta_url or cta_url != expected_url or expected_url not in body:
            checks["cta_links"] = False
            issues.append(f"Email {index}: CTA URL is missing or does not match the product URL.")

        parsed = urlparse(cta_url)
        if parsed.scheme != "https" or not parsed.netloc:
            checks["cta_links"] = False
            issues.append(f"Email {index}: CTA URL is not a valid HTTPS URL.")

        # Check every explicit dollar amount in the body and preview.
        text_to_check = body + " " + str(email.get("preview_text", ""))
        found_prices = [float(p.replace(",", "")) for p in PRICE_PATTERN.findall(text_to_check)]
        if not found_prices or any(round(p, 2) != expected_price for p in found_prices):
            checks["price_accuracy"] = False
            issues.append(
                f"Email {index}: expected price ${expected_price:.2f}; "
                f"found {found_prices if found_prices else 'no price'}."
            )

    unsupported = claim_review.get("unsupported_claims", [])
    uncertain = claim_review.get("uncertain_claims", [])
    if unsupported:
        checks["claim_review"] = False
        issues.extend([f"Unsupported claim: {claim}" for claim in unsupported])
    if uncertain:
        checks["claim_review"] = False
        issues.extend([f"Human review required for claim: {claim}" for claim in uncertain])

    failed = any(value is False for value in checks.values())
    if failed and any(not checks[k] for k in ("cta_links", "price_accuracy", "email_count")):
        status = "FAIL"
    elif failed:
        status = "REVIEW"
    else:
        status = "PASS"

    return {"status": status, "issues": issues, "checks": checks}
