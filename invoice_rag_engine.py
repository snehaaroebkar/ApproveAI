import os
import json
from openai import OpenAI
 
# Initialize client (Ensure OPENAI_API_KEY environment variable is set)
client = OpenAI()
 
# 1. Simulating Data Retrieval (RAG Component)
# In production, this data comes from your Vector DB using user queries
def retrieve_sap_purchase_order(po_number: str):
    """
    Simulates retrieving reference data from your secure cloud system / SAP database.
    """
    mock_sap_db = {
        "PO-2026-99": {
            "vendor_name": "Apex Cloud Solutions",
            "allowed_items": [
                {"item": "Enterprise AI SaaS License", "unit_price": 1200.00, "qty": 10},
                {"item": "Cloud Storage Add-on", "unit_price": 150.00, "qty": 5}
            ],
            "payment_terms": "Net 30"
        }
    }
    return mock_sap_db.get(po_number, None)
 
# 2. RAG Prompt Engineering for Flawless Extraction & Matching
def run_invoice_rag_pipeline(raw_document_text: str, po_number: str):
    # Retrieve reference truth from database
    po_reference_data = retrieve_sap_purchase_order(po_number)
    if not po_reference_data:
        return {"status": "Error", "message": "Reference PO not found in SAP database."}
 
    system_prompt = """
    You are an expert financial AI engine auditing invoices for an enterprise running SAP. 
    You are given raw text from an incoming invoice and the official Purchase Order (PO) truth data from SAP.
    Tasks:
    1. Extract all line items, values, and vendor names from the invoice text.
    2. Cross-reference and match them against the allowed items in the PO data.
    3. Generate a strict SAP-compliant JSON output containing extraction details and match flags.
    CRITICAL RULE: Set match_verified to false if prices/quantities diverge or if vendor names do not match.
    """
 
    user_content = f"""
    [SAP REFERENCE PURCHASE ORDER]
    {json.dumps(po_reference_data, indent=2)}
 
    [INCOMING INVOICE TEXT]
    {raw_document_text}
    """
 
    # Call LLM with strict JSON format enforcement
    response = client.chat.completions.create(
        model="gpt-4o",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.0
    )
    return json.loads(response.choices[0].message.content)
 
# --- SHOWCASE DEMO EXECUTION ---
if __name__ == "__main__":
    # Simulated email/PDF text extraction result
    sample_invoice_text = """
    INVOICE #INV-88271
    Vendor: Apex Cloud Solutions Inc.
    Associated PO: PO-2026-99
    Line Items:
    1. Enterprise AI SaaS License - Qty: 10 - Unit Price: $1200.00 - Total: $12,000.00
    2. Cloud Storage Add-on - Qty: 5 - Unit Price: $175.00 - Total: $875.00
    Total Due: $12,875.00
    Please remit payment via Net 30 terms.
    """
    print("🚀 Triggering Hackathon RAG-Invoice Engine...")
    sap_payload = run_invoice_rag_pipeline(sample_invoice_text, po_number="PO-2026-99")
    print("\n📦 Structured SAP Output Generated:")
    print(json.dumps(sap_payload, indent=2))