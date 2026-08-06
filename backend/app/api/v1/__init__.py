from fastapi import APIRouter
from backend.app.api.v1.auth import router as auth_router
from backend.app.api.v1.mcp_tools import router as mcp_router
from backend.app.api.v1.rag_memory import router as rag_memory_router
from backend.app.api.v1.agent_routes import router as agent_router
from backend.app.api.v1.hitl_routes import router as hitl_router

api_router = APIRouter(prefix="/v1")
api_router.include_router(auth_router)
api_router.include_router(mcp_router)
api_router.include_router(rag_memory_router)
api_router.include_router(agent_router)
api_router.include_router(hitl_router)
