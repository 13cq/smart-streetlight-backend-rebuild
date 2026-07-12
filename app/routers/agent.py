from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.agent import AgentChatRequest, AgentChatResponse
from app.services.agent_context import build_agent_context
from app.services.llm_client import generate_agent_answer
from app.services.agent_intent import extract_device_code_from_question, detect_question_intent


router = APIRouter(prefix="/agent", tags=["智能体问答"])

@router.post("/chat", response_model=AgentChatResponse)
def chat_with_agent(
    request: AgentChatRequest,
    db: Session = Depends(get_db)
):
    device_code = request.device_code

    intent = detect_question_intent(request.question)

    if not device_code:
        device_code = extract_device_code_from_question(request.question)

    print("agent device_code =", device_code)

    context = build_agent_context(
        db=db,
        device_code=device_code,
    )

    result = generate_agent_answer(
        question=request.question,
        context=context,
        intent=intent,
    )

    return AgentChatResponse(
        answer=result["answer"],
        source=result["source"],
        context_summary=context.get("context_summary", ""),
    )