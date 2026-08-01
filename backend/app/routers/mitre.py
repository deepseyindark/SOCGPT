from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.detection.mitre import MITRE_MAPPING
from app.models import Alert, User
from app.schemas import MitreTechniqueOut

router = APIRouter(prefix="/mitre", tags=["mitre"])


@router.get("/techniques", response_model=list[MitreTechniqueOut])
def list_techniques(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Coverage view: every technique this platform's rule engine can
    currently detect, plus how many alerts have actually been raised for
    it. Zero-count rows are deliberately included — they show what's
    covered but hasn't fired yet, not just what's fired.
    """
    counts_by_rule = dict(
        db.query(Alert.rule_name, func.count(Alert.id))
        .group_by(Alert.rule_name)
        .all()
    )

    return [
        MitreTechniqueOut(
            rule_name=rule_name,
            technique_id=technique.technique_id,
            technique_name=technique.name,
            tactic=technique.tactic,
            url=technique.url,
            alert_count=counts_by_rule.get(rule_name, 0),
        )
        for rule_name, technique in MITRE_MAPPING.items()
    ]
