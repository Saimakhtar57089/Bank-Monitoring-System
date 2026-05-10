from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models.case import Case, CaseStatusEnum
from app.models.user import User
from app.schemas.case import CaseCreate, CaseUpdate, CaseResponse
from app.utils.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=CaseResponse)
async def create_case(case: CaseCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_case = Case(
        **case.model_dump(),
        created_by=current_user.id,
        status=CaseStatusEnum.open
    )
    db.add(new_case)
    await db.commit()
    await db.refresh(new_case)
    return new_case

@router.get("/", response_model=List[CaseResponse])
async def get_cases(status: CaseStatusEnum | None = None, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    query = select(Case)
    if status:
        query = query.where(Case.status == status)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(case_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

@router.patch("/{case_id}", response_model=CaseResponse)
async def update_case(case_id: int, case_update: CaseUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    update_data = case_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(case, field, value)
    await db.commit()
    await db.refresh(case)
    return case
