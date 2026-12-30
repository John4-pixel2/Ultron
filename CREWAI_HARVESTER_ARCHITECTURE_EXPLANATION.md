# CrewAI Parallel Harvester - Architecture & Flow Explanation

## How It Works: The Distribution Strategy

### 🎯 **High-Level Architecture**

The CrewAI Parallel Harvester uses a **multi-agent, multi-level parallelization** approach:

```
┌─────────────────────────────────────────────────────────────┐
│                    HARVEST COORDINATOR                       │
│  (CrewAI Agent - Orchestrates the entire operation)         │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  BATCH DISTRIBUTOR                           │
│  (Splits sources into optimal batches)                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              PARALLEL BATCH PROCESSORS                      │
│  (Multiple batches processed simultaneously)               │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              LOAD BALANCED AGENTS                            │
│  (Content Fetcher, Analyzer, QA agents)                    │
└─────────────────────────────────────────────────────────────┘
```

## 📊 **Distribution Strategy: Multi-Level Parallelization**

### Level 1: **Batch-Level Parallelization**
```python
# Input: 100 sources
sources = [
    "https://git1file.com/langchain-ai/langchain",
    "https://docs.python.org/3/",
    "https://api.github.com/users/python",
    # ... 97 more sources
]

# Step 1: Categorize and batch
batches = create_batches(sources, batch_size=5)
# Result: 20 batches of 5 sources each

# Step 2: Process batches in parallel (max 3 concurrent)
async def process_all_batches():
    semaphore = asyncio.Semaphore(3)  # Max 3 batches at once
    tasks = []
    for batch in batches:
        task = process_batch_with_semaphore(semaphore, batch)
        tasks.append(task)

    # All 3 batches run simultaneously!
    results = await asyncio.gather(*tasks)
```

### Level 2: **Source-Level Parallelization (within each batch)**
```python
# Each batch processes its sources in parallel
async def process_batch(batch):
    # Batch has 5 sources
    sources = batch.sources  # [url1, url2, url3, url4, url5]

    # Process all 5 sources simultaneously
    tasks = []
    for source in sources:
        task = harvest_single_source(source)
        tasks.append(task)

    # All 5 sources in this batch run simultaneously!
    batch_results = await asyncio.gather(*tasks)
    return batch_results
```

### Level 3: **Agent-Level Load Balancing**
```python
# For each source, select optimal agent
async def harvest_single_source(source):
    # Select agent based on source type and current load
    agent_name = load_balancer.select_agent(source.source_type)

    # Agent processes the source
    result = await agent.process(source)

    # Update load balancer with performance
    load_balancer.update_performance(agent_name, response_time, success)

    return result
```

## 🔄 **Actual Flow Example**

Let's say you have **20 sources**:

```
INPUT SOURCES (20 total):
├── GitHub repos (8)
├── Documentation (6)
├── APIs (4)
└── Web pages (2)
```

### **Step 1: Categorization**
```python
categorized_sources = [
    HarvestSource(url="github1", type=SourceType.GITHUB),
    HarvestSource(url="docs1", type=SourceType.DOCUMENTATION),
    HarvestSource(url="api1", type=SourceType.API),
    # ... 17 more
]
```

### **Step 2: Batch Creation**
```python
batches = [
    Batch_1: [github1, docs1, api1, web1, github2],  # 5 sources
    Batch_2: [github3, docs2, api2, github4, docs3],  # 5 sources
    Batch_3: [github5, docs4, api3, github6, docs5],  # 5 sources
    Batch_4: [github7, docs6, api4, github8, web2]    # 5 sources
]
```

### **Step 3: Parallel Batch Processing**
```
TIME 0.0s: Start Batch_1, Batch_2, Batch_3 (max 3 concurrent)
TIME 0.1s: └─ Batch_1 processing 5 sources in parallel
TIME 0.1s: └─ Batch_2 processing 5 sources in parallel
TIME 0.1s: └─ Batch_3 processing 5 sources in parallel

TIME 0.3s: Batch_1 completes (5 sources done)
TIME 0.3s: Start Batch_4 (now 3 batches running again)

TIME 0.6s: All batches complete (20 sources total)
```

### **Step 4: Agent Load Balancing**
For each source within each batch:
```
github1  → ContentFetcher Agent (load: 1/5)
docs1    → ContentFetcher Agent (load: 2/5)
api1     → ContentFetcher Agent (load: 3/5)
web1     → ContentFetcher Agent (load: 4/5)
github2  → ContentAnalyzer Agent (load: 1/3)  # Different agent!

# Load balancer distributes based on:
# - Agent current load
# - Agent capacity
# - Historical performance
# - Source type specialization
```

## ⚡ **Performance Benefits**

### **Without Parallelization (Sequential)**
```
Source 1: 0.5s ────────┐
Source 2: 0.5s         ────────┐
Source 3: 0.5s                 ────────┐
Source 4: 0.5s                         ────────┐
... (20 sources total)                         ────────┐
Total Time: 20 × 0.5s = 10.0 seconds
```

### **With CrewAI Parallel Harvester**
```
Batch 1 (5 sources): 0.5s ────────┐
Batch 2 (5 sources): 0.5s ────────┐  (3 batches concurrent)
Batch 3 (5 sources): 0.5s ────────┐
Batch 4 (5 sources): 0.5s         ────────┐
Total Time: ~1.5 seconds (6.7x faster!)
```

## 🎛️ **Configuration Options**

### **Batch Size Control**
```python
# Smaller batches = more parallelism, more overhead
batch_size = 3   # More concurrent batches, less per batch
batch_size = 10  # Fewer concurrent batches, more per batch

# Optimal: 3-7 sources per batch
```

### **Concurrency Limits**
```python
# Control maximum parallelism
max_concurrent_batches = 3  # System resource limit
max_concurrent_sources = 5  # Per-batch limit

# Total concurrency = 3 × 5 = 15 sources simultaneously
```

### **Agent Capacity**
```python
# Agent-specific limits
load_balancer.register_agent("content_fetcher", max_capacity=5)
load_balancer.register_agent("content_analyzer", max_capacity=3)
load_balancer.register_agent("quality_assessor", max_capacity=2)

# Prevents agent overload
```

## 🔄 **Load Balancing Algorithm**

### **Agent Selection Logic**
```python
def select_agent(source_type):
    # 1. Filter available agents (not overloaded)
    available = [
        agent for agent in agents
        if agent.current_load < agent.max_capacity * 0.8
    ]

    # 2. Score based on performance
    best_agent = min(available, key=calculate_score)

    return best_agent

def calculate_score(agent):
    load_score = agent.current_load / agent.max_capacity
    response_score = agent.avg_response_time / 10.0
    success_score = 1.0 - agent.success_rate

    return load_score + response_score + success_score
```

### **Dynamic Rebalancing**
- **Real-time monitoring** of agent performance
- **Automatic redistribution** when agents get overloaded
- **Performance-based routing** to fastest agents
- **Graceful degradation** when agents fail

## 📈 **Scaling Characteristics**

### **Linear Scaling (Up to System Limits)**
```
Sources: 10  → Time: 0.5s  (10 concurrent)
Sources: 50  → Time: 1.5s  (15 concurrent max)
Sources: 100 → Time: 3.0s  (15 concurrent max)
Sources: 500 → Time: 15.0s (15 concurrent max)
```

### **Bottlenecks**
1. **System Resources** (CPU, memory, network)
2. **Rate Limits** (API endpoints, websites)
3. **Agent Capacity** (configurable limits)
4. **Database Connections** (knowledge base)

## 🎯 **Answer to Your Question**

### **"Will it pick up a load of sources links at once and hand it out to multiple harvesters?"**

**YES - exactly!** Here's how:

1. **Input**: You provide 100+ source links at once
2. **Distribution**: System automatically splits into optimal batches
3. **Parallel Processing**: Multiple batches run simultaneously
4. **Agent Assignment**: Each source gets assigned to the best available agent
5. **Load Balancing**: Work distributed evenly across all agents
6. **Real-time Optimization**: System adapts based on performance

### **"Or other way?"**

The system is designed to **handle many sources at once** and distribute them efficiently, rather than processing one at a time. This provides:

- **Massive Performance Gains** (10-100x faster)
- **Resource Efficiency** (optimal CPU/network utilization)
- **Fault Tolerance** (one failure doesn't stop others)
- **Scalability** (handle hundreds of sources simultaneously)

The CrewAI Parallel Harvester is essentially a **distributed harvesting system** that takes a large list of sources and intelligently distributes them across multiple specialized agents working in parallel!
