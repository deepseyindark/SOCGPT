import ipaddress

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from app.models import User
from app.schemas import ProviderResultOut, ThreatIntelResponse
from app.threat_intel.engine import enrich_ip

router = APIRouter(prefix="/threat-intel", tags=["threat-intel"])


@router.get("/ip/{ip}", response_model=ThreatIntelResponse)
def lookup_ip(ip: str, current_user: User = Depends(get_current_user)):
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        raise HTTPException(status_code=400, detail="That doesn't look like a valid IP address")

    results, cached = enrich_ip(ip)

    return ThreatIntelResponse(
        ip=ip,
        cached=cached,
        providers=[ProviderResultOut(**r.__dict__) for r in results],
    )
