# Routing and subscription connections

Checked on 2026-10-09. Native Codex and Claude Code remain the default launch paths. Gateway requests need a selected provider/model, authentication and a known billing path.

OmniRoute's [provider documentation](https://github.com/diegosouzapw/OmniRoute/wiki/Environment) describes Codex and Claude Code OAuth connectors. A connector's existence does not establish provider approval or included subscription billing.

[Official OpenAI documentation](https://learn.chatgpt.com/docs/sign-in-with-chatgpt) permits ChatGPT plan usage in participating integrations, with a separate permission for plan consumption. OmniRoute's approval was not established by the documentation checked here.

[Anthropic's authentication guidance](https://support.claude.com/en/articles/13189465-log-in-to-your-claude-account) prefers API authentication for third-party tools. It allows certain third-party access at its discretion, can charge usage credits instead of included limits, and prohibits misrepresenting a client's identity or improperly routing third-party traffic against subscription limits. [Its Agent SDK update](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) also describes supported SDK and third-party subscription use. This is not verification of OmniRoute's connector.

For this project, use each official assistant with its existing subscription login unless the owner selects a verified gateway connection. Do not import the assistants' token files. The gateway starts on `127.0.0.1:20128`; complete its onboarding locally, then select a provider and model. No provider account, model inference, paid fallback or automatic billing change was configured during installation.

The gateway launcher uses upstream `omniroute run` with an explicit loopback endpoint and model. Its key comes from `VEYRENTH_OMNIROUTE_KEY`. [Upstream CLI integration guidance](https://github.com/diegosouzapw/OmniRoute/blob/release/v3.8.51/docs/guides/CLI-INTEGRATIONS.md) documents these launchers. Local credentials and data live under ignored `_skills/.state/omniroute`, with environment secrets readable only by their owner.
