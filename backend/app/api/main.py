from fastapi import APIRouter

from app.modules.organizations.routes import router as workspace
from app.modules.requirements.routes import router as requirements
from app.modules.releases.routes import router as releases
from app.modules.evidence.routes import router as evidence
from app.modules.issues.routes import router as issues
from app.modules.signoff.routes import router as signoff
from app.modules.support.routes import router as support

api_router = APIRouter()
api_router.include_router(workspace)
api_router.include_router(requirements)
api_router.include_router(releases)
api_router.include_router(evidence)
api_router.include_router(issues)
api_router.include_router(signoff)
api_router.include_router(support)
