from fastapi import APIRouter
from sqlalchemy import select

from app.detection.engine import ensure_detection_rules
from app.models.detection_rule import DetectionRule
from app.routes.dependencies import CurrentUser, Database
from app.schemas.api import DetectionRuleResponse

router = APIRouter(prefix="/api/detection-rules", tags=["detection-rules"])


@router.get("", response_model=list[DetectionRuleResponse])
def list_detection_rules(
    current_user: CurrentUser,
    db: Database,
) -> list[DetectionRule]:
    ensure_detection_rules(db)
    db.commit()
    return list(db.scalars(select(DetectionRule).order_by(DetectionRule.id)))
