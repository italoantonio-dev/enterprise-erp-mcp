# Enterprise ERP MCP — Synthetic Demo

A small MCP server that demonstrates scoped, read-only access to a synthetic ERP order catalog and a human-review proposal flow. It is an independent portfolio implementation; it does not connect to Sankhya, an enterprise database, or any customer system.

> **Safety boundary:** All records are fictional fixtures. The server is bound to loopback by default. Demo bearer tokens are generated locally and held by the process; the static verifier is for local demonstration only, not production identity management.

## Architecture

```mermaid
flowchart LR
    C[MCP client] -->|HTTP + bearer token| V[FastMCP static demo verifier]
    V --> S[Scope checks<br/>erp:read / erp:propose]
    S --> T[Allowlisted MCP tools]
    T --> R[ERP demo service]
    R --> D[(Synthetic in-memory order fixtures)]
    T -->|proposal only| H[Pending human approval<br/>no ERP write performed]
```

## MCP tools

| Tool | Required scope | Behavior |
|---|---|---|
| `list_erp_domains` | `erp:read` | Lists the single allowlisted synthetic domain |
| `search_sales_orders` | `erp:read` | Filters a small fixture set by status, with a bounded result limit |
| `get_sales_order` | `erp:read` | Fetches one exact demo order identifier |
| `propose_order_status_change` | `erp:propose` | Returns a pending proposal; does not modify the order |

The read token cannot see or call the proposal tool. The proposal token carries both `erp:read` and `erp:propose`. No write, delete, arbitrary SQL, or direct database tool is exposed.

## Install and run

Requirements: Python 3.12 or newer.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Generate ephemeral local demo tokens without placing them in the repository, then start the server:

```bash
export DEMO_READ_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export DEMO_PROPOSAL_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
PYTHONPATH=src python -m enterprise_erp_mcp.server
```

The MCP endpoint is `http://127.0.0.1:8000/mcp`. Configure your MCP client to send the appropriate token as an HTTP bearer credential. `DEMO_READ_TOKEN` supports read tools only; `DEMO_PROPOSAL_TOKEN` supports the read tools and proposal tool. Keep both values in the local shell/environment, never in source control or screenshots.

Stop the process with `Ctrl-C` when finished.

## Run the local unit tests

```bash
python -m unittest discover -s tests -v
```

The tests exercise the synthetic service and token-claim mapping. A local HTTP/MCP smoke check was also performed with generated ephemeral tokens and synthetic records; it was not a production or ERP integration test.

## Technical description

`service.py` contains a bounded in-memory fixture set and validation for read queries and status-change proposals. `auth_config.py` maps locally supplied demo tokens to distinct client identities and scopes, rejects short or reused tokens, and does not persist token values. `server.py` registers FastMCP tools with scope requirements and starts the HTTP transport on loopback.

The proposal operation is intentionally non-persistent. It demonstrates a governance boundary—an agent can request a change, but this demo has no approval workflow or capability to apply the change.

## Limitations

- No connection to a real ERP, database, network, or enterprise identity provider.
- Static token verification and in-memory demo records are not production authentication or storage.
- The dataset is small, fictional, and not representative of a real company.
- The proposal endpoint only returns a pending object; it does not notify a reviewer or apply a transaction.
- No write, delete, arbitrary query, audit backend, rate limit, or deployment hardening is included.
- This project does not establish production security or ERP compatibility.

## 90-second walkthrough

1. Show the diagram and explain the separation between authentication, tool scopes, and the synthetic service.
2. Connect with the read token and list/search the demo orders.
3. Point out that the read-only token does not expose `propose_order_status_change`.
4. Connect with the proposal token and submit a synthetic status-change proposal.
5. Show that the response is pending human approval and the order fixture remains unchanged.
6. Close by stating that no real ERP, SQL database, customer records, or enterprise credentials are involved.

## LinkedIn project description

**Enterprise ERP MCP — Synthetic Demo** is an independent FastMCP server demonstrating how an agent-facing ERP tool catalog can use explicit scopes, bounded read-only queries, and a proposal-only path for changes. It uses fictional in-memory orders and never connects to an enterprise ERP or database. The static bearer verifier is for local demonstration only; the project does not claim production authentication or ERP integration.

## LinkedIn post draft

I’ve built a small **Enterprise ERP MCP** demo around a simple rule: an agent should not get unrestricted access to an ERP just because it can call tools.

This independent FastMCP implementation uses fictional in-memory orders, an allowlisted read-only catalog, and separate `erp:read` and `erp:propose` scopes. A proposed order-status change is returned as pending human approval; it does not write to the order.

There is no connection to a real ERP, database, customer dataset, or company credential. The static token verifier is deliberately limited to local demonstration and is not production identity management.

The point is to make the access boundary visible: narrow tools, explicit scopes, synthetic data, and no hidden write path.

#AppliedAI #MCP #EnterpriseAI #AIEngineering #Python #ERP
