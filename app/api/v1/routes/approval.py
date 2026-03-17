from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import auth_guard, get_db
from app.application.services.approval_service import ApprovalService
from app.domain.schemas.requests import ApprovalDecisionRequest
from app.domain.schemas.responses import ApprovalDecisionResponse, ApprovalTaskResponse

router = APIRouter(prefix="/approval", tags=["approval"])


@router.get("/pending", response_model=list[ApprovalTaskResponse])
def list_pending(
    user_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _: str = Depends(auth_guard),
) -> list[ApprovalTaskResponse]:
    return ApprovalService(db).list_pending(user_id=user_id)


@router.post("/{task_id}/approve", response_model=ApprovalDecisionResponse)
def approve_task(
    task_id: str,
    req: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
    _: str = Depends(auth_guard),
) -> ApprovalDecisionResponse:
    trace_id, _ = ApprovalService(db).approve_and_resume(task_id, req.decided_by, req.comment)
    db.commit()
    return ApprovalDecisionResponse(task_id=task_id, status="approved", trace_id=trace_id)


@router.post("/{task_id}/reject", response_model=ApprovalDecisionResponse)
def reject_task(
    task_id: str,
    req: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
    _: str = Depends(auth_guard),
) -> ApprovalDecisionResponse:
    trace_id = ApprovalService(db).reject(task_id, req.decided_by, req.comment)
    db.commit()
    return ApprovalDecisionResponse(task_id=task_id, status="rejected", trace_id=trace_id)
