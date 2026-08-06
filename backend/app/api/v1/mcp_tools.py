from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from backend.app.core.security import require_admin
from backend.app.models.user import User
from backend.app.mcp.tools import MCP_TOOL_REGISTRY
from backend.app.mcp.client import mcp_client

router = APIRouter(prefix="/mcp", tags=["Model Context Protocol (MCP)"])

class DirectToolCallRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]

@router.get("/tools")
def list_mcp_tools(admin_user: User = Depends(require_admin)):
    """Admin endpoint to inspect registered enterprise MCP tools and JSON schemas."""
    tools = []
    for name, info in MCP_TOOL_REGISTRY.items():
        tools.append({
            "name": name,
            "description": info["description"],
            "input_schema": info["input_schema"]
        })
    return {"tools": tools}

@router.post("/execute")
def test_execute_mcp_tool(
    payload: DirectToolCallRequest,
    admin_user: User = Depends(require_admin)
):
    """Admin endpoint to test direct execution of an enterprise MCP tool."""
    if payload.tool_name not in MCP_TOOL_REGISTRY:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown MCP tool '{payload.tool_name}'"
        )
    
    handler = MCP_TOOL_REGISTRY[payload.tool_name]["handler"]
    try:
        result = handler(payload.arguments)
        return {
            "status": "success",
            "tool_name": payload.tool_name,
            "output": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"MCP Tool Execution Error: {str(e)}"
        )
