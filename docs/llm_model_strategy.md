# LLM Model Strategy for Master Sommelier

## Available Providers & Models

### FreeLLMAPI Stack (16+ Providers → ~1.7B tokens/month)

FreeLLMAPI aggregates free tiers from multiple providers:

| Provider | Free Tier | Models | Why Free |
|----------|-----------|--------|----------|
| **Groq** | 6.0M tokens | Llama 3.3 70B, Qwen3, etc. | Promotion |
| **Google Gemini** | Free tier | Gemini models | Developer promotion |
| **OpenRouter** | 21 free models | Nex-N2-Pro, GPT-OSS, etc. | Aggregator |
| **GitHub Models** | Free | GPT-4.1, GPT-4o | GitHub integration |
| **Cloudflare** | Free | Kimi K2, GLM-4.7 | Cloudflare AI |
| **HuggingFace** | Free | Router to free models | Open source |
| **Pollinations** | Free | GPT-OSS 20B | Anonymous access |
| **LLM7** | Free | GPT-OSS, Llama 3.1 | Aggregator |
| **+8 more** | Various | Various | Different strategies |

### Current FreeLLMAPI Models (Groq-focused)

| Model | Size | Strength | Use Case |
|-------|------|----------|----------|
| **Qwen3 Coder** | ? | Code-specialized | Code generation, debugging |
| **GLM-4.5 Air** | ? | Fast, efficient | Quick tasks, chat |
| **Nemotron 3 Super 120B** | 120B | Large, powerful | Complex reasoning |
| **Qwen3-Next 80B** | 80B | Balanced | General purpose |
| **GPT-OSS 120B** | 120B | Large, powerful | Complex reasoning |
| **Llama 3.3 70B (free)** | 70B | Balanced | General purpose |
| **GPT-OSS 20B** | 20B | Fast, efficient | Quick tasks |
| **Nemotron 3 Nano 30B** | 30B | Efficient | Balanced tasks |
| **Liquid LFM 2.5 1.2B** | 1.2B | Ultra-fast | Simple tasks, classification |
| **Poolside Laguna M.1** | ? | Code-specialized | Code generation |

### Paid Models (15.0M tokens)
| Model | Size | Strength | Use Case |
|-------|------|----------|----------|
| **Llama 3.3 70B** | 70B | Balanced | General purpose |
| **Llama 4 Scout** | ? | Latest | Cutting-edge performance |
| **Qwen3 32B (Groq)** | 32B | Fast on Groq | Real-time tasks |
| **Llama 3.1 8B Instant** | 8B | Ultra-fast | Real-time, low-latency |

### Additional OpenRouter Models (Direct Access)

| Model | Size | Strength | Use Case | Cost |
|-------|------|----------|----------|------|
| **Nex-N2-Pro** | 397B (17B active MoE) | Agentic, coding, research | Complex workflows, long-horizon tasks | $0.50/$2.50 per 1M (free tier available) |
| **Nex-N2-mini** | 35B (3B active MoE) | Faster agentic | Balanced speed/quality | Free tier available |
| **GPT-4.1** | ? | State-of-the-art | Complex tasks | Paid |
| **GPT-4o** | ? | Multimodal | Vision + text | Paid |

### Nex-N2-Pro Details

**Specifications:**
- **Architecture**: Mixture of Experts (397B total, 17B active)
- **Base**: Qwen3.5-397B-A17B
- **Context Window**: 262k tokens
- **Capabilities**: Text + Image input, reasoning, function calling, structured outputs
- **License**: Apache 2.0 (commercial use permitted)
- **Specialization**: Coding, tool use, deep research, long-horizon agentic workflows

**Key Features:**
- **Agentic Thinking**: Adaptive reasoning that adjusts depth per step
- **Unified Workflow**: Planning → Code → Debug → Iteration in single loop
- **Multimodal**: Accepts text and images
- **Open Source**: Available on HuggingFace and ModelScope

**Benchmarks:**
- SWE-Bench Pro: 58.8 (competitive with GPT-5.5, Opus 4.7)
- Terminal-Bench 2.1: 75.3 (excellent for coding)
- BrowseComp: 83.7 (strong for research)
- GDPval: 1585 (long-horizon tasks)

**Why Nex-N2-Pro for Master Sommelier:**
- Perfect for ArchitectAgent (strategic planning + coding)
- Excellent for long-horizon agentic workflows
- Supports function calling (tool use)
- Large context window (262k) for complex project analysis
- Open source with free tier on OpenRouter

## Strategic Recommendations

### Provider Strategy

#### Option 1: FreeLLMAPI (Recommended for Cost)
- **Total Capacity**: ~1.7B tokens/month across 16+ providers
- **Pros**: Free, automatic load balancing, diverse models
- **Cons**: Rate limits may vary by provider, less control
- **Best for**: Development, testing, cost-sensitive production

#### Option 2: Direct Groq (Current Setup)
- **Total Capacity**: 6.0M tokens/month (free) + 15.0M (paid)
- **Pros**: Fast, reliable, consistent performance
- **Cons**: Limited to Groq models, smaller free tier
- **Best for**: Production, speed-critical applications

#### Option 3: Direct OpenRouter (Premium)
- **Total Capacity**: Pay-per-use, access to 21+ free models
- **Pros**: Access to Nex-N2-Pro, GPT-4.1, GPT-4o, etc.
- **Cons**: Paid for premium models, API key management
- **Best for**: High-quality requirements, specific model needs

### 1. **Primary Model: Llama 3.3 70B (free)**
- **Why**: Best balance of quality, speed, and cost
- **Use for**:
  - ArchitectAgent (strategic planning)
  - TruthValidatorAgent (validation)
  - General reasoning tasks
- **Cost**: Free (6.0M tokens/month via Groq)
- **Alternative**: FreeLLMAPI (1.7B tokens/month)

### 2. **Code Specialist: Qwen3 Coder (free)**
- **Why**: Optimized for code generation
- **Use for**:
  - DeveloperAI (code implementation)
  - CodeAuditorAgent (code review)
  - CodeMapper (code analysis)
- **Cost**: Free (6.0M tokens/month)

### 3. **Fast Tasks: Llama 3.1 8B Instant (paid)**
- **Why**: Ultra-fast for simple tasks
- **Use for**:
  - TriageAgent (quick classification)
  - Simple chat responses
  - Real-time interactions
- **Cost**: 15.0M tokens (worth it for speed)

### 4. **Complex Reasoning: Nemotron 3 Super 120B (free)**
- **Why**: Largest free model for complex tasks
- **Use for**:
  - ReflectiveAnalyzerAgent (pattern analysis)
  - Complex strategic decisions
  - When quality > speed
- **Cost**: Free (6.0M tokens/month)

## Agent-Specific Model Mapping

```json
{
  "agent_model_mapping": {
    "architect_agent": {
      "primary_model": "llama-3.3-70b-versatile",
      "fallback_models": ["nemotron-3-super-120b", "qwen3-next-80b"],
      "reasoning": "Strategic planning requires balanced quality and speed"
    },
    "developer_ai": {
      "primary_model": "qwen3-coder",
      "fallback_models": ["llama-3.3-70b-versatile", "poolside-laguna-m1"],
      "reasoning": "Code generation benefits from code-specialized models"
    },
    "code_auditor_agent": {
      "primary_model": "qwen3-coder",
      "fallback_models": ["llama-3.3-70b-versatile"],
      "reasoning": "Code review requires code understanding"
    },
    "truth_validator_agent": {
      "primary_model": "llama-3.3-70b-versatile",
      "fallback_models": ["nemotron-3-super-120b"],
      "reasoning": "Validation requires high-quality reasoning"
    },
    "triage_agent": {
      "primary_model": "llama-3.1-8b-instant",
      "fallback_models": ["liquid-lfm-2.5-1.2b", "glm-4.5-air"],
      "reasoning": "Classification needs speed over quality"
    },
    "reflective_analyzer_agent": {
      "primary_model": "nemotron-3-super-120b",
      "fallback_models": ["gpt-oss-120b", "llama-3.3-70b-versatile"],
      "reasoning": "Pattern analysis benefits from largest models"
    }
  }
}
```

## Cost Optimization Strategy

### Token Budget Allocation (6.0M free + 15.0M paid = 21.0M total)
- **High-frequency agents** (Triage, TriageRetriever): 30% → 6.3M tokens
  - Use: Llama 3.1 8B Instant (paid) or Liquid LFM 2.5B (free)
- **Medium-frequency agents** (Developer, CodeAuditor): 40% → 8.4M tokens
  - Use: Qwen3 Coder (free)
- **Low-frequency agents** (Architect, Validator, Reflective): 30% → 6.3M tokens
  - Use: Llama 3.3 70B (free) or Nemotron 120B (free)

### Fallback Chain
1. **Primary model** (optimized for agent)
2. **Free fallback** (if primary fails)
3. **Paid fallback** (if quality critical)
4. **Simulation mode** (if all LLMs fail)

## Implementation Priority

### Phase 1: Immediate (Today)
- ✅ Configure Llama 3.3 70B as default
- ✅ Configure Qwen3 Coder for code tasks
- ✅ Update `config/agent_model_mapping.json`

### Phase 2: Short-term (This Week)
- Configure Llama 3.1 8B Instant for TriageAgent
- Add Nemotron 120B for ReflectiveAnalyzerAgent
- Implement model-specific cost tracking

### Phase 3: Long-term (Next Week)
- Implement dynamic model selection based on task complexity
- Add model performance monitoring
- Optimize token usage per agent

## Monitoring Metrics
- **Cost per agent**: Track token usage per agent
- **Success rate per model**: Which models work best for which agents
- **Latency per model**: Speed vs. quality trade-offs
- **Fallback rate**: How often primary model fails

## Conclusion
**Recommended stack:**
- **Free tier**: Llama 3.3 70B, Qwen3 Coder, Nemotron 120B
- **Paid tier**: Llama 3.1 8B Instant (for speed-critical tasks)
- **Total cost**: $0 (free tier) + minimal (paid tier for speed)

This strategy maximizes quality while minimizing cost, using free models for most tasks and paid models only when speed is critical.
