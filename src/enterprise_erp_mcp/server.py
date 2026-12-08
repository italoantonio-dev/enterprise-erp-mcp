from __future__ import annotations

import os

from fastmcp import FastMCP
from fastmcp.server.auth import require_scopes
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

from .auth_config import create_demo_token_entries
from .service import (
    get_sales_order as _get_sales_order,
    list_erp_domains as _list_erp_domains,
    propose_order_status_change as _propose_order_status_change,
    search_sales_orders as _search_sales_orders,
)


_token_entries = create_demo_token_entries(
    os.getenv("DEMO_READ_TOKEN"),
    os.getenv("DEMO_PROPOSAL_TOKEN"),
)
_verifier = StaticTokenVerifier(
    tokens=_token_entries,
    required_scopes=["erp:read"],
)

mcp = FastMCP(name="Enterprise ERP MCP — Synthetic Demo", auth=_verifier)


@mcp.tool(auth=require_scopes("erp:read"))
def list_erp_domains() -> dict[str, dict[str, object]]:
    """List the explicitly allowlisted, synthetic ERP domains."""
    return _list_erp_domains()


@mcp.tool(auth=require_scopes("erp:read"))
def search_sales_orders(status: str | None = None, limit: int = 10) -> list[dict[str, object]]:
    """Search a small synthetic order set; read-only and bounded."""
    return _search_sales_orders(status=status, limit=limit)


@mcp.tool(auth=require_scopes("erp:read"))
def get_sales_order(order_id: str) -> dict[str, object] | None:
    """Fetch one exact synthetic order by its demo identifier."""
    return _get_sales_order(order_id)


@mcp.tool(auth=require_scopes("erp:propose"))
def propose_order_status_change(order_id: str, new_status: str, reason: str) -> dict[str, object]:
    """Create a no-side-effect proposal requiring human review."""
    return _propose_order_status_change(order_id, new_status, reason)


def main() -> None:
    mcp.run(
        transport="http",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
    )


if __name__ == "__main__":
    main()
