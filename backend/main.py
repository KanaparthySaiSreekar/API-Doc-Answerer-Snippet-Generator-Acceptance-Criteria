from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import asyncio
import time

from config import settings
from database import get_db, init_db, Document, Query, CodeSnippet
from schemas import (
    DocumentCreate, DocumentResponse, QueryRequest,
    QueryResponse, AnswerResult, Citation, CodeSnippetResponse
)
from doc_ingestion import ingest_document
from vector_store import vector_store
from ai_service import get_ai_service

# Initialize FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": settings.api_title,
        "version": settings.api_version
    }


@app.post("/api/documents", response_model=DocumentResponse, status_code=201)
async def create_document(
    title: str = Form(...),
    doc_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Ingest a new API documentation file

    - **title**: Document title
    - **doc_type**: Type of document ('openapi' or 'markdown')
    - **file**: The documentation file to ingest
    """
    try:
        # Read file content
        content = await file.read()
        content_str = content.decode('utf-8')

        # Parse and ingest document
        metadata, chunks = ingest_document(title, doc_type, content_str)

        # Save to database
        db_doc = Document(
            title=title,
            doc_type=doc_type.lower(),
            content=content_str,
            metadata=metadata
        )
        db.add(db_doc)
        db.commit()
        db.refresh(db_doc)

        # Add to vector store
        vector_store.add_documents(db_doc.id, chunks)

        return db_doc

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to ingest document: {str(e)}")


@app.get("/api/documents", response_model=List[DocumentResponse])
async def list_documents(db: Session = Depends(get_db)):
    """List all ingested documents"""
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    return documents


@app.get("/api/documents/{doc_id}", response_model=DocumentResponse)
async def get_document(doc_id: int, db: Session = Depends(get_db)):
    """Get a specific document by ID"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@app.delete("/api/documents/{doc_id}", status_code=204)
async def delete_document(doc_id: int, db: Session = Depends(get_db)):
    """
    Delete a document

    This will also remove it from the vector store and affect retrieval behavior
    """
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete from vector store
    vector_store.delete_document(doc_id)

    # Delete from database (cascades to queries and snippets)
    db.delete(doc)
    db.commit()

    return None


@app.post("/api/query", response_model=AnswerResult)
async def ask_question(
    request: QueryRequest,
    db: Session = Depends(get_db)
):
    """
    Ask a question about the API documentation

    Returns an answer with citations and code snippets in multiple languages
    """
    start_time = time.time()

    try:
        # Check if we have any documents
        doc_count = db.query(Document).count()
        if doc_count == 0:
            raise HTTPException(
                status_code=400,
                detail="No documents available. Please ingest API documentation first."
            )

        # Search for relevant context
        context_chunks = vector_store.search(
            request.question,
            n_results=settings.max_retrieval_docs
        )

        if not context_chunks:
            return AnswerResult(
                question=request.question,
                answer="I couldn't find relevant information in the ingested documentation. Please add more documentation or rephrase your question.",
                citations=[],
                snippets=[]
            )

        # Get AI service
        ai_service = get_ai_service()

        # Generate answer with citations
        answer, citations_list = ai_service.generate_answer_with_citations(
            request.question,
            context_chunks
        )

        # Generate code snippets
        snippets = ai_service.generate_code_snippets(
            request.question,
            answer,
            context_chunks,
            languages=["curl", "python", "javascript"]
        )

        # Save query to database
        db_query = Query(
            question=request.question,
            answer=answer,
            citations=[c for c in citations_list]
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)

        # Save code snippets
        for snippet in snippets:
            db_snippet = CodeSnippet(
                query_id=db_query.id,
                language=snippet["language"],
                code=snippet["code"]
            )
            db.add(db_snippet)

        db.commit()

        elapsed_time = time.time() - start_time
        print(f"Query processed in {elapsed_time:.2f} seconds")

        # Convert citations to proper format
        formatted_citations = [
            Citation(**c) for c in citations_list
        ]

        return AnswerResult(
            question=request.question,
            answer=answer,
            citations=formatted_citations,
            snippets=snippets
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")


@app.get("/api/history", response_model=List[QueryResponse])
async def get_query_history(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get query history

    - **limit**: Maximum number of queries to return (default: 50)
    """
    queries = db.query(Query).order_by(Query.created_at.desc()).limit(limit).all()

    # Convert to response format
    results = []
    for query in queries:
        results.append(QueryResponse(
            id=query.id,
            question=query.question,
            answer=query.answer,
            citations=[Citation(**c) for c in query.citations],
            snippets=[
                CodeSnippetResponse(
                    id=s.id,
                    language=s.language,
                    code=s.code,
                    created_at=s.created_at
                ) for s in query.snippets
            ],
            created_at=query.created_at
        ))

    return results


@app.get("/api/history/{query_id}", response_model=QueryResponse)
async def get_query_by_id(query_id: int, db: Session = Depends(get_db)):
    """Get a specific query by ID"""
    query = db.query(Query).filter(Query.id == query_id).first()
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")

    return QueryResponse(
        id=query.id,
        question=query.question,
        answer=query.answer,
        citations=[Citation(**c) for c in query.citations],
        snippets=[
            CodeSnippetResponse(
                id=s.id,
                language=s.language,
                code=s.code,
                created_at=s.created_at
            ) for s in query.snippets
        ],
        created_at=query.created_at
    )


@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get system statistics"""
    doc_count = db.query(Document).count()
    query_count = db.query(Query).count()
    snippet_count = db.query(CodeSnippet).count()

    return {
        "documents": doc_count,
        "queries": query_count,
        "snippets": snippet_count
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
