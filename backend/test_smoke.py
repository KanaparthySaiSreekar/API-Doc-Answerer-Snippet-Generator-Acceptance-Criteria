"""
Smoke test demonstrating the full flow:
1. Ingest documentation
2. Ask a question
3. Verify answer includes ≥2 citations and 2 snippets
4. Verify history shows the saved Q&A
"""

import pytest
import time
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

from main import app
from database import Base, get_db
from vector_store import vector_store

# Setup test database
TEST_DATABASE_URL = "sqlite:///./test_api_docs.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module")
def client():
    """Create test client"""
    # Create test database tables
    Base.metadata.create_all(bind=engine)

    # Reset vector store for testing
    vector_store.reset()

    client = TestClient(app)
    yield client

    # Cleanup
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_api_docs.db"):
        os.remove("test_api_docs.db")


def test_smoke_full_flow(client):
    """
    Smoke test: Full flow from document ingestion to Q&A retrieval

    This test verifies:
    - Document ingestion works
    - Q&A generation produces answers with citations and snippets
    - History persists and can be retrieved
    """

    print("\n=== Starting Smoke Test ===")

    # Step 1: Ingest sample documentation
    print("\n1. Ingesting sample OpenAPI documentation...")

    sample_openapi = """
openapi: 3.0.0
info:
  title: Invoice API
  version: 1.0.0
  description: API for managing invoices

paths:
  /invoices:
    post:
      summary: Create a new invoice
      description: Creates a new invoice with customer and item details
      operationId: createInvoice
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - customer_id
                - items
              properties:
                customer_id:
                  type: string
                  description: Customer identifier
                items:
                  type: array
                  items:
                    type: object
                    properties:
                      description:
                        type: string
                      amount:
                        type: number
      responses:
        '201':
          description: Invoice created successfully
    """

    # Upload document
    files = {'file': ('invoice_api.yaml', sample_openapi, 'application/x-yaml')}
    data = {'title': 'Invoice API Documentation', 'doc_type': 'openapi'}

    response = client.post("/api/documents", files=files, data=data)
    assert response.status_code == 201, f"Failed to upload document: {response.text}"

    doc_id = response.json()["id"]
    print(f"   ✓ Document uploaded successfully (ID: {doc_id})")

    # Verify document was stored
    response = client.get(f"/api/documents/{doc_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Invoice API Documentation"
    print("   ✓ Document verified in database")

    # Step 2: Ask a question
    print("\n2. Asking question: 'How do I create an invoice?'")

    start_time = time.time()
    response = client.post(
        "/api/query",
        json={"question": "How do I create an invoice?"}
    )
    elapsed_time = time.time() - start_time

    assert response.status_code == 200, f"Query failed: {response.text}"
    result = response.json()

    print(f"   ✓ Query completed in {elapsed_time:.2f} seconds")

    # Step 3: Verify answer structure
    print("\n3. Verifying answer structure...")

    assert "question" in result, "Response missing 'question' field"
    assert "answer" in result, "Response missing 'answer' field"
    assert "citations" in result, "Response missing 'citations' field"
    assert "snippets" in result, "Response missing 'snippets' field"

    print(f"   ✓ Response structure valid")

    # Step 4: Verify answer content
    print("\n4. Verifying answer content...")

    assert result["question"] == "How do I create an invoice?"
    assert len(result["answer"]) > 0, "Answer is empty"
    assert len(result["answer"]) >= 50, "Answer too short (should be 3-6 sentences)"

    print(f"   ✓ Answer: {result['answer'][:100]}...")

    # Step 5: Verify citations (≥2 required)
    print("\n5. Verifying citations (requirement: ≥2)...")

    citations = result["citations"]
    assert len(citations) >= 2, f"Expected ≥2 citations, got {len(citations)}"

    for i, citation in enumerate(citations, 1):
        assert "source" in citation, f"Citation {i} missing 'source'"
        assert "content" in citation, f"Citation {i} missing 'content'"
        assert len(citation["content"]) > 0, f"Citation {i} has empty content"
        print(f"   ✓ Citation {i}: {citation['source']}")

    print(f"   ✓ Total citations: {len(citations)}")

    # Step 6: Verify code snippets (≥2 required)
    print("\n6. Verifying code snippets (requirement: ≥2)...")

    snippets = result["snippets"]
    assert len(snippets) >= 2, f"Expected ≥2 snippets, got {len(snippets)}"

    languages_seen = set()
    for snippet in snippets:
        assert "language" in snippet, "Snippet missing 'language'"
        assert "code" in snippet, "Snippet missing 'code'"
        assert len(snippet["code"]) > 0, "Snippet has empty code"

        language = snippet["language"]
        languages_seen.add(language)

        # Verify code looks syntactically valid (basic check)
        code = snippet["code"]
        assert len(code) > 20, f"{language} snippet too short"

        print(f"   ✓ {language} snippet ({len(code)} chars)")

    # Verify snippets are in different languages
    assert len(languages_seen) >= 2, f"Expected snippets in ≥2 languages, got {len(languages_seen)}"
    print(f"   ✓ Total snippets: {len(snippets)} in {len(languages_seen)} languages")

    # Step 7: Verify history
    print("\n7. Verifying history...")

    response = client.get("/api/history")
    assert response.status_code == 200

    history = response.json()
    assert len(history) >= 1, "History is empty"

    # Find our query in history
    our_query = None
    for item in history:
        if item["question"] == "How do I create an invoice?":
            our_query = item
            break

    assert our_query is not None, "Query not found in history"

    # Verify history item structure
    assert "id" in our_query
    assert "question" in our_query
    assert "answer" in our_query
    assert "citations" in our_query
    assert "snippets" in our_query
    assert "created_at" in our_query

    print(f"   ✓ Query found in history (ID: {our_query['id']})")
    print(f"   ✓ History contains {len(our_query['citations'])} citations")
    print(f"   ✓ History contains {len(our_query['snippets'])} snippets")

    # Step 8: Verify we can retrieve the specific query
    print("\n8. Verifying query retrieval by ID...")

    response = client.get(f"/api/history/{our_query['id']}")
    assert response.status_code == 200

    retrieved_query = response.json()
    assert retrieved_query["question"] == "How do I create an invoice?"
    assert len(retrieved_query["citations"]) >= 2
    assert len(retrieved_query["snippets"]) >= 2

    print(f"   ✓ Query successfully retrieved by ID")

    # Step 9: Verify performance requirement (≤6 seconds)
    print("\n9. Verifying performance requirement (≤6 seconds)...")

    assert elapsed_time <= 6.0, f"Query took {elapsed_time:.2f}s, exceeds 6s requirement"
    print(f"   ✓ Performance requirement met: {elapsed_time:.2f}s")

    # Step 10: Test negative case - no documents
    print("\n10. Testing error handling (no relevant documents)...")

    # Delete the document
    response = client.delete(f"/api/documents/{doc_id}")
    assert response.status_code == 204

    # Ask a question with no documents
    response = client.post(
        "/api/query",
        json={"question": "How do I create an invoice?"}
    )

    # Should still return 200 but with a message about no documents
    assert response.status_code in [200, 400]

    if response.status_code == 200:
        result = response.json()
        # Should indicate no relevant information found
        assert "couldn't find" in result["answer"].lower() or \
               "no" in result["answer"].lower() or \
               len(result["citations"]) == 0
        print("   ✓ Appropriate response when no documents available")
    else:
        # 400 error with appropriate message
        assert "No documents" in response.json()["detail"]
        print("   ✓ Appropriate error when no documents available")

    print("\n=== Smoke Test Completed Successfully ===\n")
    print("Summary:")
    print(f"  • Document ingestion: ✓")
    print(f"  • Q&A generation: ✓")
    print(f"  • Citations: {len(citations)} (≥2 required) ✓")
    print(f"  • Code snippets: {len(snippets)} (≥2 required) ✓")
    print(f"  • History persistence: ✓")
    print(f"  • Performance: {elapsed_time:.2f}s (≤6s required) ✓")
    print(f"  • Error handling: ✓")


def test_stats_endpoint(client):
    """Test the stats endpoint"""
    response = client.get("/api/stats")
    assert response.status_code == 200

    stats = response.json()
    assert "documents" in stats
    assert "queries" in stats
    assert "snippets" in stats


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"


if __name__ == "__main__":
    # Run with: python -m pytest test_smoke.py -v -s
    print("Run tests with: python -m pytest test_smoke.py -v -s")
