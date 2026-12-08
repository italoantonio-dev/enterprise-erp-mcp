from __future__ import annotations

from copy import deepcopy


_ALLOWED_STATUSES = frozenset({"open", "approved", "closed"})

# Deliberately synthetic fixtures. No ERP connection or customer data is used.
_ORDERS = (
    {
        "order_id": "SO-DEMO-1001",
        "account_name": "Demo Components LLC",
        "status": "open",
        "currency": "USD",
        "total_amount": 1240.00,
        "created_at": "2026-01-15",
        "item_count": 3,
        "synthetic": True,
    },
    {
        "order_id": "SO-DEMO-1002",
        "account_name": "Sample Manufacturing Co.",
        "status": "approved",
        "currency": "USD",
        "total_amount": 5875.50,
        "created_at": "2026-02-02",
        "item_count": 7,
        "synthetic": True,
    },
    {
        "order_id": "SO-DEMO-1003",
        "account_name": "Example Logistics Ltd.",
        "status": "closed",
        "currency": "USD",
        "total_amount": 910.25,
        "created_at": "2026-02-18",
        "item_count": 1,
        "synthetic": True,
    },
)


def list_erp_domains() -> dict[str, dict[str, object]]:
    """Return the allowlisted, read-only domains in this synthetic demo."""
    return {
        "sales_orders": {
            "description": "Synthetic sales-order records for demonstration",
            "read_only": True,
            "synthetic": True,
        }
    }


def search_sales_orders(*, status: str | None = None, limit: int = 10) -> list[dict[str, object]]:
    """Search the bounded in-memory fixture set; this never queries an ERP."""
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
        raise ValueError("limit must be an integer between 1 and 50")
    if status is not None:
        if not isinstance(status, str) or status not in _ALLOWED_STATUSES:
            raise ValueError("status must be one of: open, approved, closed")
    matches = [order for order in _ORDERS if status is None or order["status"] == status]
    return deepcopy(matches[:limit])


def get_sales_order(order_id: str) -> dict[str, object] | None:
    """Return an exact synthetic order match, without broad query capabilities."""
    if not isinstance(order_id, str) or not order_id.startswith("SO-DEMO-"):
        return None
    for order in _ORDERS:
        if order["order_id"] == order_id:
            return deepcopy(order)
    return None


def propose_order_status_change(order_id: str, new_status: str, reason: str) -> dict[str, object]:
    """Create a non-persistent proposal; no ERP record is changed."""
    if get_sales_order(order_id) is None:
        raise ValueError("order_id must identify an existing synthetic demo order")
    if not isinstance(new_status, str) or new_status not in _ALLOWED_STATUSES:
        raise ValueError("new_status must be one of: open, approved, closed")
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
        raise ValueError("reason must contain 1 to 500 characters")
    return {
        "proposal_id": f"DEMO-PROPOSAL-{order_id.removeprefix('SO-DEMO-')}-{new_status}",
        "order_id": order_id,
        "requested_status": new_status,
        "reason": reason.strip(),
        "status": "pending_human_approval",
        "synthetic": True,
        "changes_applied": False,
    }
