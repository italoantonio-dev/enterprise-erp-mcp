from __future__ import annotations


def create_demo_token_entries(
    read_token: str | None,
    proposal_token: str | None,
) -> dict[str, dict[str, object]]:
    """Build ephemeral, local-demo token claims; never read token values from files."""
    tokens = [token for token in (read_token, proposal_token) if token]
    if any(not isinstance(token, str) or len(token) < 32 for token in tokens):
        raise ValueError("demo bearer tokens must contain at least 32 characters")
    if read_token and proposal_token and read_token == proposal_token:
        raise ValueError("read and proposal demo tokens must be distinct")

    entries: dict[str, dict[str, object]] = {}
    if read_token:
        entries[read_token] = {
            "client_id": "synthetic-read-only-agent",
            "scopes": ["erp:read"],
        }
    if proposal_token:
        entries[proposal_token] = {
            "client_id": "synthetic-proposal-reviewer",
            "scopes": ["erp:read", "erp:propose"],
        }
    return entries
