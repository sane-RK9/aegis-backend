import uuid
from typing import Any
from fastapi import APIRouter, HTTPException, Query, Depends  # noqa: F401
from sqlmodel import select, col, func

from app import crud
from app.api.deps import SessionDep, CurrentUser, require_role
from app.models import (
    Grievance, GrievanceCreate, GrievancePublic, GrievancesPublic, 
    GrievanceUpdate, RoleEnum, GrievanceStatus
)

router = APIRouter(prefix="/grievances", tags=["grievances"])

@router.post("/", response_model=GrievancePublic)
async def create_grievance(
    *, session: SessionDep, current_user: CurrentUser, item_in: GrievanceCreate
) -> Any:
    """
    Submit a new grievance.
    """
    # Logic: If anonymous, we don't store ID, but we might verify they are a student via JWT
    submitter_id = None if item_in.is_anonymous else current_user.id
    grievance = await crud.create_grievance(
        session=session, grievance_in=item_in, submitter_id=submitter_id
    )
    return grievance

@router.get("/", response_model=GrievancesPublic)
async def read_grievances(
    session: SessionDep, 
    current_user: CurrentUser, 
    skip: int = 0, 
    limit: int = 100,
    status: GrievanceStatus | None = None
) -> Any:
    """
    Get grievances. 
    Students see their own. Authority/Admin see all relevant to Dept.
    """
    query = select(Grievance)
    
    # Filter Logic
    if current_user.role == RoleEnum.STUDENT:
        query = query.where(Grievance.submitter_id == current_user.id)
    # Else (Admin/Authority): View all (or filter by dept logic - omitted for brevity)
    
    if status:
        query = query.where(Grievance.status == status)

    # Pagination
    count_query = select(func.count()).select_from(query.subquery())
    count = await session.exec(count_query)
    total = count.one()

    query = query.order_by(col(Grievance.created_at).desc()).offset(skip).limit(limit)
    result = await session.exec(query)
    grievances = result.all()

    return GrievancesPublic(data=grievances, count=total)

@router.patch("/{id}", response_model=GrievancePublic, dependencies=[Depends(require_role([RoleEnum.AUTHORITY, RoleEnum.ADMIN]))])
async def update_grievance_status(
    *, session: SessionDep, id: uuid.UUID, update_in: GrievanceUpdate
) -> Any:
    """
    Authority updates status/remark.
    """
    grievance = await session.get(Grievance, id)
    if not grievance:
        raise HTTPException(status_code=404, detail="Grievance not found")
    
    update_data = update_in.model_dump(exclude_unset=True)
    grievance.sqlmodel_update(update_data)
    session.add(grievance)
    await session.commit()
    await session.refresh(grievance)
    return grievance