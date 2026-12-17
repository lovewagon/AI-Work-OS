# SKYDIVE AI OS - Sprint 1

## Start

From the repository root in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\Start-Skydive.ps1 -Install
```

Open http://127.0.0.1:8765/docs. The API binds to localhost only.

## Safety model

- Screenshots are saved locally under data/screenshots.
- Click, typing and hotkey actions require an explicit approval token.
- Approval tokens expire after 120 seconds and can be used once.
- PyAutoGUI's fail-safe is enabled: move the pointer to the top-left corner to abort an active PyAutoGUI action.
- Only a small hotkey allowlist is accepted. No arbitrary shell execution endpoint is exposed.
- Review data/audit.jsonl for an append-only local action record.

## API flow

1. POST /actions/request with an action.
2. Inspect the returned action and approval token.
3. Only after human review, POST /actions/approve/{token}.

This sprint provides deterministic local controls, not autonomous vision or an LLM planner yet. Do not expose the API to the network.
