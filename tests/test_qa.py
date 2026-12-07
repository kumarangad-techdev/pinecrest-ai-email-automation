from app.qa_engine import run_qa

def sample_email(price="$49.00", url="https://pinecrest.example/ember-stove"):
    return {
        "sequence": 1,
        "purpose": "Friendly reminder",
        "subject_options": ["A little camp cooking?", "Your stove is waiting", "Ready for your next trip?"],
        "preview_text": "Take another look at the Ember Mini Camp Stove for $49.00.",
        "body": f"Take another look at the Ember Mini Camp Stove for {price}. See the product: {url}",
        "cta_text": "View product",
        "cta_url": url,
    }

def test_price_mismatch_is_flagged():
    product = {"price": 49.00, "url": "https://pinecrest.example/ember-stove"}
    emails = [sample_email(price="$59.00") for _ in range(3)]
    result = run_qa(product, emails, {"unsupported_claims": [], "uncertain_claims": []})
    assert result["checks"]["price_accuracy"] is False
    assert result["status"] == "FAIL"

def test_missing_or_wrong_link_is_flagged():
    product = {"price": 49.00, "url": "https://pinecrest.example/ember-stove"}
    emails = [sample_email(url="https://wrong.example/product") for _ in range(3)]
    result = run_qa(product, emails, {"unsupported_claims": [], "uncertain_claims": []})
    assert result["checks"]["cta_links"] is False
    assert result["status"] == "FAIL"

def test_valid_sample_passes():
    product = {"price": 49.00, "url": "https://pinecrest.example/ember-stove"}
    emails = [sample_email() for _ in range(3)]
    result = run_qa(product, emails, {"unsupported_claims": [], "uncertain_claims": []})
    assert result["status"] == "PASS"
