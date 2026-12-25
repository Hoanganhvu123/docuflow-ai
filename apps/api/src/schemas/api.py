"""Pydantic v2 request schemas for DocuFlow AI."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AuthRegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=6)
    name: str | None = None


class AuthLoginRequest(BaseModel):
    email: str
    password: str


class CreateDocumentRequest(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    doc_type: str = Field(default="Contract")
    counterparty: str = Field(default="Counterparty Inc.")
    content: str = Field(min_length=5)


class AddCommentRequest(BaseModel):
    author: str = Field(default="Legal Counsel")
    body: str = Field(min_length=1, max_length=2000)


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=10)
    document_id: str | None = None
    title: str | None = None


class ChatMessageInput(BaseModel):
    role: str
    content: str


class CopilotChatRequest(BaseModel):
    model: str = Field(default="google/gemini-2.5-flash")
    document_id: str | None = None
    messages: list[ChatMessageInput]
