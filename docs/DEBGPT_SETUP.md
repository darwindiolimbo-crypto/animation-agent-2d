# Optional DebGPT setup

DebGPT is a general-purpose terminal client for language models. It is **not** a foundation model, a video generator, or a ready-made multi-agent production orchestrator. It needs a separately configured model backend such as Google Gemini, an OpenAI-compatible endpoint, Anthropic, or a self-hosted backend.

## Install in this repository

From the repository root in GitHub Codespaces or another Linux development environment:

```bash
bash scripts/setup_debgpt.sh
```

This creates a project-local `.venv`, installs this project and DebGPT, and checks that the DebGPT command starts. It does not contact a model provider.

## Configure a model

Run the interactive configuration wizard:

```bash
.venv/bin/debgpt config
```

Choose the provider you actually have access to and enter its credential only in the wizard or the provider's supported secret mechanism. Then start an interactive session with:

```bash
.venv/bin/debgpt
```

Provider notes:

- **Google Gemini:** available through DebGPT's Google frontend. A Gemini API key may incur provider charges when requests are sent. No key is included in this repository, and this setup does not use an existing key automatically.
- **Debian Inference Portal:** OpenAI-compatible, but sign-in is restricted to eligible Debian Developers and Debian Maintainers. Do not assume an ordinary GitHub or Debian user account grants access.
- **Self-hosted backends:** require the model server and suitable compute to be installed and running.
- **Dry-run:** useful for inspecting assembled prompts without sending them to a model; it is not an operational reasoning backend.

DebGPT's configuration wizard is the source of truth for the installed version's provider settings. Do not copy API keys into tracked files, commit `~/.config/debgpt/config.toml`, or paste secrets into chat.

## Animation Agent 2D integration status

This setup installs DebGPT as an optional developer-side terminal tool only. The current Animation Agent 2D production CLI does **not** call DebGPT, delegate the 12 departments to it, or use it as an autonomous production brain. That requires a separate, tested orchestration adapter with structured inputs/outputs, timeouts, failure handling, audit logs, and explicit provider selection.

The existing production safeguards remain unchanged:

- No provider fallback.
- No paid model requests without explicit authorization.
- No automatic publishing; publishing remains disabled.
- A prompt, script, storyboard, or still image is not a completed video.

Official references:

- [DebGPT project README](https://salsa.debian.org/deeplearning-team/debgpt/-/blob/main/README.md)
- [Debian Inference Portal access and API documentation](https://inference.debian.net/doc)
