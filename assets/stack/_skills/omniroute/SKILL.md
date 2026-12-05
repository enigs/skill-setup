---
name: omniroute
description: Operate Veyrenth's optional local OmniRoute gateway, inspect its readiness and launch an explicitly chosen model connection. Use for gateway setup or routing requests; ordinary coding keeps native subscription logins.
---

# OmniRoute for Veyrenth

Run `python3 _skills/veyrenth-dev-stack/scripts/stack.py doctor` first.

Start the loopback gateway with `python3 _skills/veyrenth-dev-stack/scripts/stack.py gateway`. It uses an isolated project data directory and leaves dashboard onboarding to the owner. Start-up verifies that the chosen port is free. Do not stop another process to obtain the port.

The owner connects a provider in the local dashboard. Keep credentials out of chat, tracked files and command-line arguments. Confirm the actual provider/model and billing path before a model request. Never silently choose a cheaper model or paid fallback.

Launch an explicitly chosen gateway model with:

```sh
python3 _skills/veyrenth-dev-stack/scripts/stack.py launch codex --gateway --model MODEL_ID
python3 _skills/veyrenth-dev-stack/scripts/stack.py launch claude --gateway --model MODEL_ID
```

Set `VEYRENTH_OMNIROUTE_KEY` in the local environment for gateway authentication. The controller passes the variable name rather than putting its value on argv. Native launches omit `--gateway` and preserve normal subscription authentication.

Read `_skills/veyrenth-dev-stack/references/routing.md` for subscription restrictions and verified upstream references. A working gateway health check is not proof of a working provider or included subscription billing.
