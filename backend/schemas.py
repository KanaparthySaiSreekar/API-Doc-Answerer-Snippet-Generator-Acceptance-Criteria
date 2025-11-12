from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class DocumentCreate(BaseModel):
    """Schema for creating a new document"""
    title: str = Field(..., description="Document title")
    doc_type: str = Field(..., description="Document type: 'openapi' or 'markdown'")
    content: str = Field(..., description="Document content")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")


class DocumentResponse(BaseModel):
    """Schema for document response"""
    id: int
    title: str
    doc_type: str
    metadata: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class Citation(BaseModel):
    """Schema for a citation"""
    source: str = Field(..., description="Source document or section")
    content: str = Field(..., description="Cited content")
    doc_id: Optional[int] = Field(None, description="Document ID")


class CodeSnippetResponse(BaseModel):
    """Schema for code snippet response"""
    id: int
    language: str
    code: str
    created_at: datetime

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    """Schema for query request"""
    question: str = Field(..., description="User question")


class QueryResponse(BaseModel):
    """Schema for query response"""
    id: int
    question: str
    answer: str
    citations: List[Citation]
    snippets: List[CodeSnippetResponse]
    created_at: datetime

    class Config:
        from_attributes = True


class AnswerResult(BaseModel):
    """Schema for immediate answer result"""
    question: str
    answer: str
    citations: List[Citation]
    snippets: List[Dict[str, str]]
