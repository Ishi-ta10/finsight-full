from fastapi import APIRouter

from models.schemas import AnomalyScanResponse, FlaggedTransaction
from services.anomaly_detection import scan_user_transactions

router = APIRouter(prefix="/anomaly", tags=["anomaly"])


@router.post("/scan/{user_id}", response_model=AnomalyScanResponse)
def scan(user_id: int):
    """Run Isolation Forest over the user's transactions and flag anomalies."""
    flagged = scan_user_transactions(user_id)
    return AnomalyScanResponse(
        user_id=user_id,
        newly_flagged_count=len(flagged),
        flagged=[FlaggedTransaction(**f) for f in flagged],
    )
