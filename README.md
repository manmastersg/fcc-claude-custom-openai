# FCC Claude — Custom OpenAI Provider Patch

Extends [free-claude-code](https://github.com/Alishahryar1/free-claude-code) with support for **arbitrary OpenAI-compatible endpoints** (Kilo, Together AI, Perplexity, or any private endpoint) beyond the 17 fixed providers.

## Quick Start

```bash
# 1. Install FCC Claude
uv tool install --python 3.14 free-claude-code --from 'git+https://github.com/Alishahryar1/free-claude-code.git'

# 2. Apply the custom provider patch
tar -xzf fcc_custom_openai_changes.tar.gz \
  -C $(uv tool dir)/free-claude-code/lib/python3.14/site-packages/

# 3. Configure your endpoint
cat > .env << 'EOF'
CUSTOM_OPENAI_BASE_URL=https://api.kilo.chat/v1
CUSTOM_OPENAI_API_KEY=sk-***
MODEL=custom_openai/your-model-name
PORT=8082
EOF

# 4. Start the server
fcc-server

# 5. Use with Claude Code
claude use http://localhost:8082
```

## What Changed

- **New provider:** `custom_openai` — configurable base URL + API key for any OpenAI-compatible chat completions endpoint
- **Env vars:** `CUSTOM_OPENAI_BASE_URL`, `CUSTOM_OPENAI_API_KEY`, `CUSTOM_OPENAI_PROXY`
- **Admin UI:** 3 new fields under Providers section
- **Model strings:** Use `custom_openai/<model-name>` in `MODEL`, `MODEL_OPUS`, etc.

## Deployment Guide

Full step-by-step instructions for a fresh machine:

➡️ **[FCC_CLAUDE_DEPLOYMENT.md](./FCC_CLAUDE_DEPLOYMENT.md)**

## Architecture

```
Claude CLI  →  fcc-server (port 8082)  →  custom_openai/provider (your endpoint)
                └─ also supports 17 other built-in providers
```

## Files

| File | Purpose |
|---|---|
| `FCC_CLAUDE_DEPLOYMENT.md` | Full deployment guide for new machines |
| `fcc_custom_openai_changes.tar.gz` | Backup archive of all patched files |
| `providers/custom_openai/__init__.py` | Provider package entry |
| `providers/custom_openai/client.py` | Provider implementation |
| `providers/custom_openai/request.py` | Generic request body builder |

## Reapplying After Update

If `uv tool install --reinstall` overwrites the patch:

```bash
tar -xzf fcc_custom_openai_changes.tar.gz \
  -C $(uv tool dir)/free-claude-code/lib/python3.14/site-packages/
```

No restart needed — Python picks up the modified files on the next import.
