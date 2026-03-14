from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.database import SessionLocal
from src.decisions.models import Decision, Option, Criteria
from src.decisions.schemas import DecisionCreate, OptionCreate, DecisionUpdate, OptionUpdate, CriteriaCreate, \
    CriteriaUpdate


async def get_user_decision(decision_id: UUID, user_id: UUID, session: AsyncSession):
    result = await session.execute(
        select(Decision).where(
            Decision.id == decision_id,
            Decision.user_id == user_id
        )
    )

    decision = result.scalar_one_or_none()

    if decision is None:
        raise HTTPException(status_code=404, detail="Decision not found")

    return decision


async def get_user_decision_with_relations(decision_id: UUID, user_id: UUID, session: AsyncSession):
    result = await session.execute(
        select(Decision)
        .where(
            Decision.id == decision_id,
            Decision.user_id == user_id
        )
        .options(
            selectinload(Decision.option_list)
            .selectinload(Option.criteria_list)
        )
    )

    decision = result.scalar_one_or_none()

    if decision is None:
        raise HTTPException(status_code=404, detail="Decision not found")

    return decision


async def get_user_decision_option(decision_id: UUID, option_id: UUID, user_id: UUID, session: AsyncSession):
    result = await session.execute(
        select(Option)
        .join(Decision)
        .where(
            Option.id == option_id,
            Option.decision_id == decision_id,
            Decision.user_id == user_id
        )
    )

    option = result.scalar_one_or_none()

    if option is None:
        raise HTTPException(status_code=404, detail="Option not found")

    return option


async def get_user_decision_option_with_relations(decision_id: UUID, option_id: UUID, user_id: UUID, session: AsyncSession):
    result = await session.execute(
        select(Option)
        .join(Decision)
        .where(
            Option.id == option_id,
            Option.decision_id == decision_id,
            Decision.user_id == user_id
        )
        .options(
            selectinload(Option.criteria_list)
        )
    )

    option = result.scalar_one_or_none()

    if option is None:
        raise HTTPException(status_code=404, detail="Option not found")

    return option


async def get_user_decision_option_criteria(decision_id: UUID, option_id: UUID, criteria_id: UUID, user_id: UUID, session: AsyncSession):
    result = await session.execute(
        select(Criteria)
        .join(Option)
        .join(Decision)
        .where(
            Criteria.id == criteria_id,
            Option.id == option_id,
            Option.decision_id == decision_id,
            Decision.user_id == user_id
        )
    )

    criteria = result.scalar_one_or_none()

    if criteria is None:
        raise HTTPException(status_code=404, detail="Criteria not found")

    return criteria


async def get_user_decisions(user_id: UUID):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Decision)
            .where(
                Decision.user_id == user_id
            )
            .options(
                selectinload(Decision.option_list)
                .selectinload(Option.criteria_list)
            )
        )

        decisions = result.scalars().all()


        return decisions


async def add_user_decision(data: DecisionCreate, user_id: UUID):
    async with SessionLocal() as session:
        decision = Decision(
            name=data.name,
            description=data.description,
            type=data.type,
            user_id=user_id,
        )

        for opt in data.option_list:
            option = Option(
                name=opt.name,
                description=opt.description
            )

            for crit in opt.criteria_list:
                option.criteria_list.append(
                    Criteria(
                        name=crit.name,
                        description=crit.description,
                        weight=crit.weight
                    )
                )

            decision.option_list.append(option)

        session.add(decision)
        await session.commit()

        return await get_user_decision_with_relations(decision.id, user_id, session)


async def update_user_decision(update_data: DecisionUpdate, decision_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        decision = await get_user_decision(decision_id, user_id, session)

        data = update_data.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(decision, field, value)

        await session.commit()

        return await get_user_decision_with_relations(decision_id, user_id, session)


async def delete_user_decision(decision_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        decision = await get_user_decision(decision_id, user_id, session)

        await session.delete(decision)
        await session.commit()


async def add_user_decision_option(data: OptionCreate, decision_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        decision = await get_user_decision(decision_id, user_id, session)

        option = Option(
            name=data.name,
            description=data.description,
            decision_id=decision.id,
        )

        for crit in data.criteria_list:
            option.criteria_list.append(
                Criteria(
                    name=crit.name,
                    description=crit.description,
                    weight=crit.weight
                )
            )

        session.add(option)
        await session.commit()

        return await get_user_decision_option_with_relations(decision_id, option.id, user_id, session)


async def update_user_decision_option(update_data: OptionUpdate, decision_id: UUID, option_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        option = await get_user_decision_option(decision_id, option_id, user_id, session)

        data = update_data.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(option, field, value)

        await session.commit()

        return await get_user_decision_option_with_relations(decision_id, option_id, user_id, session)


async def delete_user_decision_option(decision_id: UUID, option_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        option = await get_user_decision_option(decision_id, option_id, user_id, session)

        await session.delete(option)
        await session.commit()


async def add_user_decision_option_criteria(data: CriteriaCreate, decision_id: UUID, option_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        option = await get_user_decision_option(decision_id, option_id, user_id, session)

        criteria = Criteria(
            name=data.name,
            description=data.description,
            weight=data.weight,
            option_id=option.id,
        )

        session.add(criteria)
        await session.commit()

        return criteria


async def update_user_decision_option_criteria(update_data: CriteriaUpdate, decision_id: UUID, option_id: UUID, criteria_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        criteria = await get_user_decision_option_criteria(decision_id, option_id, criteria_id, user_id, session)

        data = update_data.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(criteria, field, value)

        await session.commit()

        return criteria


async def delete_user_decision_option_criteria(decision_id: UUID, option_id: UUID, criteria_id: UUID, user_id: UUID):
    async with SessionLocal() as session:
        criteria = await get_user_decision_option_criteria(decision_id, option_id, criteria_id, user_id, session)

        await session.delete(criteria)
        await session.commit()
