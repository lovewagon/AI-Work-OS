# SKYDIVE AI OS: Sprint 2

Sprint 2 adds an opt-in vision-to-plan pipeline. Model output is never executed
automatically: every proposed action is normalized by a strict allowlist and
receives a short-lived, one-use approval token.

## Included
- OpenAI-compatible vision endpoint integration using httpx.
- Screenshot upload only when the API request explicitly sets
  external_upload_consent=true and vision is enabled in local configuration.
- Bounded plans (1-5 actions), bounded text, coordinate validation, hotkey allowlist.
- Human approval token for each action.
- Audit events for plan creation and approval requests.

## Setup
Create or edit the local .env file in the repository root. Never commit it.

```dotenv
SKYDIVE_VISION_ENABLED=true
SKYDIVE_VISION_BASE_URL=https://api.openai.com/v1
SKYDIVE_VISION_MODEL=gpt-4o
SKYDIVE_VISION_API_KEY=replace-with-your-own-key
SKYDIVE_MAX_SCREENSHOT_BYTES=5000000
```

Use a vision-capable model available to your provider. Model availability varies.
Keep the API bound to 127.0.0.1; do not expose it to a LAN or the public internet.

Start with:
```powershell
.\scripts\Start-Skydive.ps1 -Install
```
Open http://127.0.0.1:8765/docs.

## Workflow
1. Call POST /vision/plan with a goal and external_upload_consent=true. This
   explicitly authorizes sending the current screenshot to the configured provider.
2. Review the returned summary and proposed actions.
3. For each action, call POST /actions/approve/{token} only after reviewing it.
4. Each token expires after 120 seconds and can be used once.

Example request:
```json
{"goal":"Open a new browser tab","external_upload_consent":true}
```

## Safety boundaries
- Vision is disabled by default.
- No model output is executed directly.
- Only click, type, and a limited hotkey set are accepted.
- Each action requires a separate approval.
- File deletion/movement, shell execution, payments, purchases, credential entry,
  and message sending are not supported by this planner.
- Screenshots may contain personal information. Review the screen before consent.
- The service is intended for a trusted local desktop session only.
- PyAutoGUI fail-safe remains enabled. Move the pointer to the upper-left corner
  to trigger its emergency stop.

## Limitations
- Coordinates use primary-display screenshot pixels.
- Multi-monitor scaling, OCR, UI Automation selectors, and semantic targeting
  are not implemented yet.
- Planner output can be wrong. Treat every proposed action as untrusted.
- Windows integration and live provider calls still require target-PC testing.
