import json
from typing import Dict, Any, List
import httpx

from backend.app.core.config import settings

class EnterpriseMCPClient:
    def __init__(self, server_url: str = None, api_key: str = None):
        host = settings.MCP_HOST
        port = settings.MCP_PORT
        self.server_url = server_url or f"http://{host}:{port}"
        self.api_key = api_key or settings.MCP_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "X-MCP-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }

    def list_available_tools(self) -> List[Dict[str, Any]]:
        """Connects to MCP Server and retrieves list of available enterprise tools & JSON schemas."""
        url = f"{self.server_url}/mcp/tools"
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url, headers=self.headers)
            if response.status_code != 200:
                raise Exception(f"Failed to fetch MCP tools: HTTP {response.status_code} - {response.text}")
            return response.json().get("tools", [])

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches a tool execution request to the MCP HTTP Server. Falls back to direct handler if HTTP is offline."""
        url = f"{self.server_url}/mcp/execute"
        payload = {
            "name": tool_name,
            "arguments": arguments
        }
        try:
            with httpx.Client(timeout=3.0) as client:
                response = client.post(url, headers=self.headers, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    content_list = data.get("content", [])
                    if content_list and content_list[0].get("type") == "text":
                        return json.loads(content_list[0].get("text"))
                    return data
        except Exception:
            pass

        # Fallback to local tool registry handler if HTTP server is offline/testing
        from backend.app.mcp.tools import MCP_TOOL_REGISTRY
        if tool_name in MCP_TOOL_REGISTRY:
            handler = MCP_TOOL_REGISTRY[tool_name]["handler"]
            return handler(arguments)
        raise Exception(f"MCP Tool [{tool_name}] execution failed and no local handler found.")

# Host Application Helper Singleton
mcp_client = EnterpriseMCPClient()
