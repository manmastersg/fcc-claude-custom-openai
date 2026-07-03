# FCC Claude — Custom Provider Deployment Guide

> **FCC Claude** (free-claude-code) is a proxy server that sits between **Claude Code CLI** and various LLM providers (NVIDIA NIM, Groq, DeepSeek, etc.), translating the Anthropic Messages API into OpenAI-compatible chat completions or native Anthropic endpoints.
>
> This guide covers deploying FCC Claude on a **fresh Linux machine** with the **custom OpenAI-compatible provider** patch (supporting arbitrary endpoints like Kilo, Together, Perplexity, etc.).

---

## Prerequisites

- **Python ≥ 3.14**
- **uv** (Python package installer, ≥ 0.11.0)
- **Claude Code CLI** (`claude`) installed and configured
- A Linux x86_64 host (tested on 7.0.0-22-generic kernel)

```bash
# Verify Python version
python3 --version          # Must be >= 3.14

# Verify uv is installed
uv --version               # Must be >= 0.11.0

# Verify Claude Code
claude --version
```

---

## 1. Install FCC Claude

Install the tool from the Alishahryar1 fork:

```bash
uv tool install --python 3.14 free-claude-code --from 'git+https://github.com/Alishahryar1/free-claude-code.git'
```

This installs four binaries:

| Binary | Purpose |
|---|---|
| `fcc-server` | Main proxy server |
| `fcc-claude` | Claude Code launcher wrapper |
| `fcc-init` | Initialize env config |
| `free-claude-code` | Same as `fcc-server` |

Verify installation:

```bash
fcc-server --help
which fcc-server   # Should be ~/.local/bin/fcc-server
```

---

## 2. Apply the Custom OpenAI Provider Patch

The base FCC Claude ships with 17–18 hardcoded providers. To add an **arbitrary OpenAI-compatible endpoint** (like Kilo), apply the patch:

### Option A: From backup archive

If you have the backup archive `fcc_custom_openai_changes.tar.gz`:

```bash
SITE_PKGS=$(uv tool dir)/free-claude-code/lib/python3.14/site-packages
tar -xzf /path/to/fcc_custom_openai_changes.tar.gz -C "$SITE_PKGS"
```

### Option B: Manual patch

Apply the changes listed in §5 below, or re-run the installation steps documented in this repo.

### Verify the patch

```bash
# Check the custom provider is registered
python3 -c "
from config.provider_catalog import PROVIDER_CATALOG
desc = PROVIDER_CATALOG.get('custom_openai')
print('custom_openai:', 'FOUND' if desc else 'MISSING')
"
```

Expected output: `custom_openai: FOUND`

---

## 3. Configuration

### Environment Variables

Create a `.env` file in the directory where you'll run `fcc-server`:

```bash
cat > .env << 'ENV_EOF'
# ==================== Required: Pick at least one provider ====================

# Custom OpenAI-Compatible (e.g. Kilo, Together, Perplexity)
CUSTOM_OPENAI_BASE_URL=https://api.kilo.chat/v1
CUSTOM_OPENAI_API_KEY=sk-your-kilo-api-key-here

# NVIDIA NIM (free tier)
NVIDIA_NIM_API_KEY=nvapi-your-nim-key-here

# Groq (free tier)
GROQ_API_KEY=gsk_your-groq-key-here

# ==================== Model Routing ====================

# Default model (prefix with the provider ID)
MODEL=custom_openai/your-model-name

# Per-tier overrides (optional)
# MODEL_OPUS=custom_openai/opus-model
# MODEL_SONNET=custom_openai/sonnet-model
# MODEL_HAIKU=custom_openai/haiku-model

# ==================== Server ====================
HOST=0.0.0.0
PORT=8082

# Optional: protect the proxy with an API key
# ANTHROPIC_AUTH_TOKEN=my-secret-token

# ==================== Messaging (optional) ====================
# MESSAGING_PLATFORM=discord   # or "telegram" or "none"
# DISCORD_BOT_TOKEN=...
# TELEGRAM_BOT_TOKEN=...
ENV_EOF
```

### Provider ID Reference

| Provider ID | Env Var for API Key | Env Var for Base URL | Default Base URL |
|---|---|---|---|
| `nvidia_nim` | `NVIDIA_NIM_API_KEY` | — | `https://integrate.api.nvidia.com/v1` |
| `open_router` | `OPENROUTER_API_KEY` | — | `https://openrouter.ai/api/v1` |
| `gemini` | `GEMINI_API_KEY` | — | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| `deepseek` | `DEEPSEEK_API_KEY` | — | `https://api.deepseek.com/anthropic` |
| `mistral` | `MISTRAL_API_KEY` | — | `https://api.mistral.ai/v1` |
| `mistral_codestral` | `CODESTRAL_API_KEY` | — | `https://codestral.mistral.ai/v1` |
| `opencode` | `OPENCODE_API_KEY` | — | `https://opencode.ai/zen/v1` |
| `opencode_go` | `OPENCODE_API_KEY` | — | `https://opencode.ai/zen/go/v1` |
| `wafer` | `WAFER_API_KEY` | — | `https://pass.wafer.ai/v1` |
| `kimi` | `KIMI_API_KEY` | — | `https://api.moonshot.ai/anthropic/v1` |
| `cerebras` | `CEREBRAS_API_KEY` | — | `https://api.cerebras.ai/v1` |
| `groq` | `GROQ_API_KEY` | — | `https://api.groq.com/openai/v1` |
| `fireworks` | `FIREWORKS_API_KEY` | — | `https://api.fireworks.ai/inference/v1` |
| `zai` | `ZAI_API_KEY` | — | `https://api.z.ai/api/anthropic/v1` |
| `lmstudio` | — | `LM_STUDIO_BASE_URL` | `http://localhost:1234/v1` |
| `llamacpp` | — | `LLAMACPP_BASE_URL` | `http://localhost:8080/v1` |
| `ollama` | — | `OLLAMA_BASE_URL` | `http://localhost:11434` |
| **`custom_openai`** 🆕 | **`CUSTOM_OPENAI_API_KEY`** | **`CUSTOM_OPENAI_BASE_URL`** | **(must be set)** |

---

## 4. Running the Server

### Basic start

```bash
fcc-server
```

The server starts on `http://0.0.0.0:8082` (configurable via `HOST` / `PORT` env vars).

### Key options

```bash
fcc-server --reload       # Auto-reload on code changes (development)
fcc-server --port 9090    # Override port
```

### Health check

```bash
curl http://localhost:8082/health
# Expected: {"status":"ok"}
```

---

## 5. Using with Claude Code

### Method A: Manual proxy URL

```bash
claude use http://localhost:8082
```

Then in Claude Code, you can reference models by provider prefix:
```
custom_openai/kilo-7b
groq/llama-3.3-70b-versatile
nvidia_nim/nvidia/nemotron-3-super-120b-a12b
```

### Method B: Via fcc-claude launcher

```bash
fcc-claude
```

This reads the `MODEL` env var and configures Claude CLI automatically.

### Model String Format

```
<provider_id>/<model_name>
```

Examples:

| Model String | What It Routes To |
|---|---|
| `custom_openai/claude-sonnet-4-20250514` | `https://api.kilo.chat/v1` → model `claude-sonnet-4-20250514` |
| `groq/llama-3.3-70b-versatile` | `https://api.groq.com/openai/v1` → model `llama-3.3-70b-versatile` |
| `nvidia_nim/nvidia/nemotron-3-super-120b-a12b` | `https://integrate.api.nvidia.com/v1` → model `nvidia/nemotron-3-super-120b-a12b` |

---

## 6. Admin Web UI

The admin panel is available at `http://localhost:8082/admin/`.

- **Configure providers**: API keys, base URLs, proxy settings
- **Model routing**: Set default model and per-tier overrides (opus/sonnet/haiku)
- **Rate limiting**: Tweak concurrency and request limits
- **Messaging**: Configure Discord / Telegram bot integration

Fields added by the custom provider patch:

| Field | Env Var | Purpose |
|---|---|---|
| Custom OpenAI API Key | `CUSTOM_OPENAI_API_KEY` | API key for your endpoint |
| Custom OpenAI Base URL | `CUSTOM_OPENAI_BASE_URL` | Full URL (e.g. `https://api.kilo.chat/v1`) |
| Custom OpenAI Proxy | `CUSTOM_OPENAI_PROXY` | HTTP proxy for outbound requests (optional) |

---

## 7. Patch Details (for reapplication)

If `uv tool install --reinstall` is run, the custom provider patch is lost. Here's exactly what was changed:

### 7.1 New files created

```
providers/custom_openai/__init__.py   — Package init, exports CustomOpenAIProvider
providers/custom_openai/client.py     — Provider class (extends OpenAIChatTransport)
providers/custom_openai/request.py    — Generic OpenAI-compatible request builder
```

### 7.2 Modified files

| File | Change |
|---|---|
| `config/provider_catalog.py` | Added `CUSTOM_OPENAI_DEFAULT_BASE` constant and `custom_openai` descriptor |
| `config/settings.py` | Added `custom_openai_base_url`, `custom_openai_api_key`, `custom_openai_proxy` fields |
| `providers/registry.py` | Added `_create_custom_openai` factory and registered in `PROVIDER_FACTORIES` |
| `api/admin_config.py` | Added 3 UI fields for the admin panel (API key, base URL, proxy) |

### 7.3 Quick reapply (from backup)

```bash
tar -xzf /path/to/fcc_custom_openai_changes.tar.gz \
  -C $(uv tool dir)/free-claude-code/lib/python3.14/site-packages/
```

---

## 8. Troubleshooting

### "Unknown provider_type: 'custom_openai'"

The patch hasn't been applied or was overwritten by a reinstall. Reapply as described in §2.

### "CUSTOM_OPENAI_API_KEY is not set"

Set the env var in your `.env` file or export it before starting `fcc-server`.

### "CUSTOM_OPENAI_BASE_URL is not set"

The custom provider requires both a base URL and API key. Without a base URL, the provider doesn't know which endpoint to call.

### Server won't start — port in use

Change the port:
```bash
PORT=9090 fcc-server
```

### Model validation fails at startup

The server validates that your configured models actually exist on the provider. If a model name is wrong, the server logs the failure and continues. Check the provider's model list endpoint.

---

## 9. Architecture Overview

```
┌──────────────┐     Anthropic Messages API      ┌─────────────────────┐
│  Claude CLI  │ ──────────────────────────────▶  │   fcc-server        │
│  (claude)    │     POST /v1/messages            │   (localhost:8082)  │
└──────────────┘                                  └──────────┬──────────┘
                                                              │
                                         ┌────────────────────┤
                                         │                    │
                                    ┌────▼────┐          ┌────▼────┐
                                    │ OpenAI  │          │ Anthropic│
                                    │ Chat    │          │ Messages │
                                    │ Compat  │          │ Native   │
                                    │ Providers│         │ Providers│
                                    └─────────┘          └─────────┘
                                         │                    │
                                    ┌────▼────┐          ┌────▼────┐
                                    │ Kilo /  │          │ OpenRouter│
                                    │ Groq /  │          │ Kimi /   │
                                    │ Nvidia  │          │ DeepSeek │
                                    │ NIM ... │          │ Wafer... │
                                    └─────────┘          └─────────┘
```

The `custom_openai` provider plugs into the **OpenAI Chat Compatible** pipeline — it converts Anthropic Messages requests into OpenAI chat completions format and forwards them to whatever base URL you configure.

---

## 10. Tips

- **Environment file precedence**: `.env` in the working directory → `~/.config/free-claude-code/managed-env` → `$FCC_ENV_FILE`
- **Start with a single provider**: Configure just `CUSTOM_OPENAI` first, verify it works, then add more
- **Check model availability**: Use `curl http://localhost:8082/v1/models` to see all discovered models
- **Debug logging**: Set `LOG_RAW_API_PAYLOADS=true` to see the actual API requests (caution: may include API keys in logs)
- **Rate limits**: Default is 40 requests per 60 seconds per provider. Adjust with `PROVIDER_RATE_LIMIT` and `PROVIDER_RATE_WINDOW`.
