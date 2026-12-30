# FreeLLMAPI Integration Guide

## Overview
FreeLLMAPI provides an OpenAI-compatible proxy that stacks free tiers from 16 LLM providers (~1.7B tokens/month) behind one endpoint. This is perfect for strengthening our system with multiple free LLM providers.

## Quick Setup (Docker)

### One-line Installation
```bash
curl -fsSL https://tashfeenahmed.github.io/freellmapi/install.sh | bash
```

This sets up:
- `~/freellmapi` directory
- Generates encryption key
- Pulls Docker image
- Starts container on port 3001

### Manual Docker Compose Setup
```bash
cd ~/freellmapi  # or your preferred directory
git clone https://github.com/tashfeenahmed/freellmapi.git
cd freellmapi

# Generate encryption key
ENCRYPTION_KEY="$(openssl rand -hex 32)"
printf "ENCRYPTION_KEY=%s\nPORT=3001\n" "$ENCRYPTION_KEY" > .env

# Start with Docker Compose
docker compose up -d
```

## Configuration

### Environment Variables
Add to your `.env` file:
```bash
# FreeLLMAPI Configuration
FREE_LLM_API_URL=http://localhost:3001/v1
FREE_LLM_API_KEY=your-unified-api-key-from-dashboard
```

### Access Dashboard
1. Open http://localhost:3001
2. Set up email + password (first run only)
3. Add provider keys on the **Keys** page
4. Reorder fallback chain as needed
5. Copy your unified API key from the Keys page header

## Supported Providers

### Free Tier Providers
- **Google Gemini** 2.5 Flash · 3.x previews
- **Groq** Llama 3.3, Llama 4, GPT-OSS, Qwen3
- **Cerebras** Qwen3 235B
- **OpenCode Zen** DeepSeek V4 Flash · Nemotron (promo)
- **Mistral** Large 3 · Medium 3.5 · Codestral · Devstral
- **OpenRouter** 21 free-tier models
- **GitHub Models** GPT-4.1 · GPT-4o
- **Cloudflare** Kimi K2 · GLM-4.7 · GPT-OSS · Granite 4
- **Cohere** Command R+ · Command-A (trial)
- **Z.ai (Zhipu)** GLM-4.5 · GLM-4.7 Flash
- **HuggingFace** Router → DeepSeek V4 · Kimi K2.6 · Qwen3
- **Ollama Cloud** GLM-4.7 · Kimi K2 · gpt-oss · Qwen3
- **Kilo Gateway** free routes (anon ok)
- **Pollinations** GPT-OSS 20B (anon ok)
- **LLM7** GPT-OSS · Llama 3.1 · GLM (anon ok)

### Custom Provider
Point at any OpenAI-compatible endpoint:
- llama.cpp
- LM Studio
- vLLM
- Local Ollama
- Remote gateway

## Integration with Our System

### Already Integrated
Our `src/ai/unified_llm_client.py` already supports FreeLLMAPI as a fallback provider:

```python
# The unified client automatically tries FreeLLMAPI if:
# 1. simple_groq_client fails
# 2. groq package not found
# 3. FREE_LLM_API_URL and FREE_LLM_API_KEY are set
```

### Usage Example
```python
from src.ai.unified_llm_client import UnifiedLLMClient

# Client automatically selects best available provider
client = UnifiedLLMClient()

# Get text response
response = client.get_text_response(
    system_prompt="You are a helpful assistant",
    user_prompt="Hello!"
)

# Check which provider was used
provider = client.get_provider()
print(f"Using provider: {provider.value}")
```

## Features

### Automatic Failover
- 429, 5xx, or timeout → skip provider
- Key goes on short cooldown
- Retry with next in fallback chain (up to 20 attempts)

### Per-Key Rate Tracking
- RPM (Requests Per Minute)
- RPD (Requests Per Day)
- TPM (Tokens Per Minute)
- TPD (Tokens Per Day)
- Router always picks keys under caps

### Sticky Sessions
- Multi-turn conversations stay on same model for 30 minutes
- Avoids hallucination spike from model switches

### Encrypted Key Storage
- API keys encrypted with AES-256-GCM
- Decryption happens in-memory before requests
- SQLite storage for persistence

### Health Checks
- Periodic probes mark keys as:
  - healthy
  - rate_limited
  - invalid
  - error
- Router automatically skips dead keys

## Exposing on LAN (Optional)

By default, container binds to 127.0.0.1 only. To expose on your LAN:

```bash
HOST_BIND=0.0.0.0 docker compose up -d
```

Then access from other devices: `http://192.168.1.x:3001`

**Warning:** Only do this on trusted networks. The proxy is single-user and guarded only by the unified API key.

## Troubleshooting

### Container Won't Start
```bash
# Check logs
docker compose logs

# Restart
docker compose restart
```

### Keys Not Working
1. Verify key format in dashboard
2. Check provider status (some have rate limits)
3. Review analytics in dashboard for error patterns

### Connection Refused
```bash
# Check if container is running
docker ps

# Check port binding
docker compose ps
```

## Monitoring

### Dashboard Analytics
- Per-request logging
- Latency tracking
- Token counts
- Success rate
- Per-provider breakdowns

### Resource Usage
- ~40 MB RSS at idle
- Runs on Node 20+
- Compatible with Raspberry Pi (ARM)

## Security Best Practices

1. **Never expose unified API key publicly**
2. **Use trusted networks for LAN access**
3. **Rotate provider keys regularly**
4. **Monitor analytics for unusual activity**
5. **Keep encryption key secure**
6. **Use HTTPS in production**

## Next Steps

1. **Install FreeLLMAPI** using Docker
2. **Add provider keys** in dashboard
3. **Configure environment variables** in your `.env`
4. **Test with unified client** to verify automatic selection
5. **Monitor dashboard** for provider performance

## Support

- GitHub: https://github.com/tashfeenahmed/freellmapi
- Issues: https://github.com/tashfeenahmed/freellmapi/issues
- Documentation: https://github.com/tashfeenahmed/freellmapi

## Summary

FreeLLMAPI provides:
- ✅ 1.7B tokens/month across 16+ providers
- ✅ OpenAI-compatible API
- ✅ Automatic failover
- ✅ Rate limit handling
- ✅ Encrypted key storage
- ✅ Admin dashboard
- ✅ Analytics & monitoring

Our system is already configured to use FreeLLMAPI as a fallback provider through the unified LLM client!
