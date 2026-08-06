import json
import asyncio
from typing import Dict, Any, Optional
from fastapi import FastAPI, Request, HTTPException, Security, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.core.config import settings
from backend.app.mcp.tools import MCP_TOOL_REGISTRY

mcp_server_app = FastAPI(
    title="ABC Bank MCP Enterprise Server",
    version="1.0.0",
    description="Standalone HTTP/SSE Model Context Protocol Server for Enterprise Banking Systems"
)

# CORS setup restricted to localhost
mcp_server_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security_bearer = HTTPBearer(auto_error=False)

def verify_mcp_auth(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)
):
    api_key_header = request.headers.get("X-MCP-API-KEY")
    bearer_token = credentials.credentials if credentials else None
    
    valid_key = settings.MCP_API_KEY
    if api_key_header != valid_key and bearer_token != valid_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing MCP Bearer token / API key header",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return True

class ExecuteToolRequest(BaseModel):
    name: str = Field(..., description="Name of the registered MCP tool")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="Input arguments matching tool schema")

@mcp_server_app.get("/mcp/tools", dependencies=[Depends(verify_mcp_auth)])
def list_tools():
    tools_list = []
    for tool_name, tool_info in MCP_TOOL_REGISTRY.items():
        tools_list.append({
            "name": tool_name,
            "description": tool_info["description"],
            "inputSchema": tool_info["input_schema"]
        })
    return {"tools": tools_list}

@mcp_server_app.post("/mcp/execute", dependencies=[Depends(verify_mcp_auth)])
def execute_tool(payload: ExecuteToolRequest):
    tool_name = payload.name
    if tool_name not in MCP_TOOL_REGISTRY:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"MCP tool '{tool_name}' is not registered on this server"
        )
    
    handler = MCP_TOOL_REGISTRY[tool_name]["handler"]
    try:
        result = handler(payload.arguments)
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result)
                }
            ],
            "isError": False
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tool execution parameter validation failed: {str(e)}"
        )

@mcp_server_app.get("/mcp/sse", dependencies=[Depends(verify_mcp_auth)])
async def sse_endpoint(request: Request):
    async def event_generator():
        # Initial connection ping event
        yield f"event: connect\ndata: {json.dumps({'status': 'connected', 'server': 'ABC Bank MCP Server'})}\n\n"
        while True:
            if await request.is_disconnected():
                break
            await asyncio.sleep(15)
            yield f"event: ping\ndata: {json.dumps({'keep_alive': True})}\n\n"
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.app.mcp.server:mcp_server_app",
        host=settings.MCP_HOST,
        port=settings.MCP_PORT,
        reload=True
    )
