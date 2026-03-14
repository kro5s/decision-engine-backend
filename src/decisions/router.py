from uuid import UUID

from fastapi import APIRouter, Response, Body
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_session
from src.decisions.schemas import DecisionCreate, OptionCreate, CriteriaCreate, DecisionUpdate, OptionUpdate, \
    CriteriaUpdate, DecisionRead, OptionRead, CriteriaRead, DecisionAiRequest, DecisionAiResponse
from src.decisions.ai import build_decision_prompt
from src.ai.openrouter_client import create_chat_completion
from src.decisions.service import add_user_decision, get_user_decisions, add_user_decision_option, \
    update_user_decision, delete_user_decision, get_user_decision_with_relations, update_user_decision_option, \
    delete_user_decision_option, add_user_decision_option_criteria, update_user_decision_option_criteria, \
    delete_user_decision_option_criteria
from src.dependencies import get_current_user
from src.models import User

router = APIRouter(prefix="/decisions", tags=["Decisions"])


@router.get("/", response_model=list[DecisionRead])
async def get_decisions(user: User = Depends(get_current_user)):
    return await get_user_decisions(user.id)


@router.post("/", response_model=DecisionRead)
async def add_decision(data: DecisionCreate, user: User = Depends(get_current_user)):
    return await add_user_decision(data, user.id)


@router.patch("/{decision_id}", response_model=DecisionRead)
async def update_decision(data: DecisionUpdate, decision_id: UUID, user: User = Depends(get_current_user)):
    return await update_user_decision(data, decision_id, user.id)


@router.delete("/{decision_id}")
async def delete_decision(decision_id: UUID, user: User = Depends(get_current_user)):
    await delete_user_decision(decision_id, user.id)

    return Response(status_code=204)


@router.get("/{decision_id}", response_model=DecisionRead)
async def get_single_decision(decision_id: UUID, user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    return await get_user_decision_with_relations(decision_id, user.id, session)


@router.post("/{decision_id}/ai", response_model=DecisionAiResponse)
async def analyze_decision(
    decision_id: UUID,
    data: DecisionAiRequest | None = Body(default=None),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    decision = await get_user_decision_with_relations(decision_id, user.id, session)
    decision_payload = DecisionRead.model_validate(decision).model_dump(mode="json")
    prompt = build_decision_prompt(decision_payload, data.prompt if data else None)
    result = await create_chat_completion(prompt)

    return DecisionAiResponse(
        text=result["text"],
        response_id=result["id"],
        model=result["model"],
    )


@router.post("/{decision_id}/options", response_model=OptionRead)
async def add_decision_option(data: OptionCreate, decision_id: UUID, user: User = Depends(get_current_user)):
    return await add_user_decision_option(data, decision_id, user.id)


@router.patch("/{decision_id}/options/{option_id}", response_model=OptionRead)
async def update_decision_option(data: OptionUpdate, decision_id: UUID, option_id: UUID, user: User = Depends(get_current_user)):
    return await update_user_decision_option(data, decision_id, option_id, user.id)


@router.delete("/{decision_id}/options/{option_id}")
async def delete_decision_option(decision_id: UUID, option_id: UUID, user: User = Depends(get_current_user)):
   await delete_user_decision_option(decision_id, option_id, user.id)

   return Response(status_code=204)


@router.post("/{decision_id}/options/{option_id}/criteria", response_model=CriteriaRead)
async def add_option_criteria(data: CriteriaCreate, decision_id: UUID, option_id: UUID, user: User = Depends(get_current_user)):
    return await add_user_decision_option_criteria(data, decision_id, option_id, user.id)


@router.patch("/{decision_id}/options/{option_id}/criteria/{criteria_id}", response_model=CriteriaRead)
async def update_option_criteria(data: CriteriaUpdate, decision_id: UUID, option_id: UUID, criteria_id: UUID, user: User = Depends(get_current_user)):
    return await update_user_decision_option_criteria(data, decision_id, option_id, criteria_id, user.id)


@router.delete("/{decision_id}/options/{option_id}/criteria/{criteria_id}")
async def delete_option_criteria(decision_id: UUID, option_id: UUID, criteria_id: UUID, user: User = Depends(get_current_user)):
    await delete_user_decision_option_criteria(decision_id, option_id, criteria_id, user.id)

    return Response(status_code=204)
