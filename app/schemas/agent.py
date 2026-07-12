from pydantic import BaseModel

class AgentChatRequest(BaseModel):
    question: str
    device_code: str | None = None

class AgentChatResponse(BaseModel):
    answer: str
    source: str
    context_summary: str