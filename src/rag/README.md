# Supabase RAG Integration for Code Mapper

🔍 **Semantic Code Search & AI-Powered Code Intelligence**

Transform your code mapper into an intelligent code understanding system with Supabase vector storage and OpenAI embeddings.

## 🚀 Features

### **🧠 Semantic Search**
- Search code using natural language queries
- Find similar functions and implementations
- Context-aware code discovery

### **📊 AI Insights**
- Automatic code summarization
- Pattern analysis and recommendations
- Project structure understanding

### **🔗 Integration**
- Seamless integration with existing code mapper
- Enhanced sitemap with AI metadata
- Interactive search interface

## 📋 Prerequisites

1. **Supabase Project** - Create at [supabase.com](https://supabase.com)
2. **OpenAI API Key** - Get from [platform.openai.com](https://platform.openai.com)
3. **Python 3.8+** - Required for async support

## 🛠️ Installation

```bash
# Install required packages
pip install supabase openai tiktoken

# Or install all dependencies
pip install -r requirements.txt
```

## ⚙️ Setup

### 1. Configure Environment

```bash
# Run setup script
python src/rag/setup_rag.py

# Or manually create .env file
cp .env.example .env
# Edit .env with your credentials
```

### 2. Setup Database Schema

Run the SQL output from the setup script in your Supabase SQL Editor:

```sql
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Code embeddings table
CREATE TABLE IF NOT EXISTS code_embeddings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    content TEXT NOT NULL,
    start_line INTEGER,
    end_line INTEGER,
    chunk_type TEXT,
    embedding vector(1536),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    file_hash TEXT
);

-- Similarity search function
CREATE OR REPLACE FUNCTION similarity_search(
    query_embedding vector(1536),
    match_threshold FLOAT DEFAULT 0.7,
    match_count INT DEFAULT 10
)
RETURNS TABLE(...)
```

### 3. Index Your Code

```bash
# Index all code from your sitemap
python -m src.rag.supabase_code_rag index

# Or specify sitemap path
python -m src.rag.supabase_code_rag index --sitemap memory/code_sitemap.json
```

## 🔍 Usage

### **Basic Search**

```bash
# Search for specific functionality
python -m src.rag.supabase_code_rag search --query "authentication system"

# Search with context
python -m src.rag.supabase_code_rag search --query "error handling" --context error
```

### **Enhanced Integration**

```bash
# Enhance sitemap with AI metadata
python -m src.rag.code_mapper_rag_integration enhance

# Get project insights
python -m src.rag.code_mapper_rag_integration insights

# Analyze code patterns
python -m src.rag.code_mapper_rag_integration patterns
```

### **Interactive Search**

```bash
# Start interactive search session
python -m src.rag.code_mapper_rag_integration interactive
```

## 📚 Code Examples

### **Python API Usage**

```python
import asyncio
from src.rag.supabase_code_rag import SupabaseCodeRAG
from src.rag.code_mapper_rag_integration import CodeMapperRAGIntegration

async def search_example():
    # Initialize RAG system
    rag = SupabaseCodeRAG()

    # Search for code
    results = await rag.search_code("database connection")
    print(f"Found {len(results)} results")

    # Get context for AI
    context = await rag.get_context_for_query("authentication")
    print(context)

async def integration_example():
    # Initialize integration
    integration = CodeMapperRAGIntegration()

    # Search with context
    results = await integration.search_project_code("API endpoints", context_type="function")

    # Generate insights
    insights = await integration.generate_project_insights()
    print(insights["recommendations"])

# Run examples
asyncio.run(search_example())
asyncio.run(integration_example())
```

### **Integration with Code Mapper**

```python
# Enhanced code mapper workflow
from runtime.code_mapper import CodeMapper
from src.rag.code_mapper_rag_integration import CodeMapperRAGIntegration

async def enhanced_code_analysis():
    # 1. Generate sitemap
    mapper = CodeMapper()
    mapper.scan_project()
    sitemap_path = mapper.generate_sitemap()

    # 2. Enhance with RAG
    integration = CodeMapperRAGIntegration()
    enhanced_sitemap = await integration.enhance_sitemap_with_rag()

    # 3. Get insights
    insights = await integration.generate_project_insights()

    return enhanced_sitemap, insights
```

## 🔧 Configuration

### **Environment Variables**

```bash
# Required
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
OPENAI_API_KEY=your_openai_api_key

# Optional
SUPABASE_SERVICE_KEY=your_supabase_service_key
DATABASE_URL=postgresql://postgres:password@db.project.supabase.co:5432/postgres
```

### **Search Parameters**

- **threshold**: Minimum similarity score (0.0-1.0, default: 0.7)
- **top_k**: Maximum results to return (default: 10)
- **max_context_length**: Maximum context characters (default: 4000)

### **Chunk Types**

The system automatically chunks code into:
- `imports` - Import statements
- `functions` - Function definitions
- `classes` - Class definitions
- `docstrings` - Documentation strings

## 📊 Performance

### **Indexing Speed**
- ~100 files/minute (depending on file size)
- Automatic change detection
- Incremental updates

### **Search Speed**
- <100ms for typical queries
- Vector similarity search
- Ranked by relevance

### **Storage Requirements**
- ~1KB per code chunk + embedding
- Typical project: 5-50MB
- Automatic cleanup of old versions

## 🎯 Use Cases

### **Code Discovery**
```bash
# Find similar implementations
python -m src.rag.supabase_code_rag search --query "similar authentication"

# Locate error handling patterns
python -m src.rag.supabase_code_rag search --query "error handling" --context error
```

### **Project Analysis**
```bash
# Understand project structure
python -m src.rag.code_mapper_rag_integration insights

# Find common patterns
python -m src.rag.code_mapper_rag_integration patterns
```

### **Developer Onboarding**
```bash
# Interactive exploration
python -m src.rag.code_mapper_rag_integration interactive

# Generate documentation
python -m src.rag.code_mapper_rag_integration enhance
```

## 🔄 Workflow Integration

### **Daily Development**
1. **Index changes**: `python -m src.rag.supabase_code_rag index`
2. **Search code**: `python -m src.rag.supabase_code_rag search --query "feature"`
3. **Get insights**: `python -m src.rag.code_mapper_rag_integration insights`

### **Code Reviews**
1. **Find similar code**: Search for existing implementations
2. **Pattern analysis**: Identify common patterns
3. **Recommendations**: Get AI suggestions

### **Documentation**
1. **Enhance sitemap**: Add AI summaries
2. **Generate insights**: Auto-generate project overview
3. **Interactive search**: Help team members explore

## 🐛 Troubleshooting

### **Common Issues**

**"Missing environment variables"**
```bash
# Check .env file
cat .env

# Set variables manually
export SUPABASE_URL="your_url"
export SUPABASE_KEY="your_key"
export OPENAI_API_KEY="your_key"
```

**"Schema setup failed"**
- Run SQL manually in Supabase SQL Editor
- Check pgvector extension is enabled
- Verify table creation

**"No search results"**
- Lower search threshold: `--threshold 0.5`
- Check if code is indexed
- Verify query terms

**"Embedding failed"**
- Check OpenAI API key
- Verify API quota
- Check network connection

### **Debug Mode**

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Check database connection
rag = SupabaseCodeRAG()
print(rag.supabase.table("code_embeddings").select("count").execute())
```

## 🚀 Advanced Usage

### **Custom Embedding Models**

```python
# Use different embedding model
response = openai.embeddings.create(
    model="text-embedding-3-large",  # Larger, more accurate
    input=text
)
```

### **Batch Operations**

```python
# Batch index multiple files
files = ["file1.py", "file2.py", "file3.py"]
for file_path in files:
    await rag.index_file(file_path)
```

### **Custom Search Functions**

```python
# Domain-specific search
async def search_api_endpoints():
    return await rag.search_code("API endpoint REST HTTP", context_type="function")

async def search_database_models():
    return await rag.search_code("database model class schema", context_type="class")
```

## 📈 Scaling

### **Large Projects**
- Use batch processing for indexing
- Implement incremental updates
- Consider Supabase tier upgrades

### **Multi-Team**
- Separate databases per team
- Shared vector store for common code
- Access control via Supabase RLS

### **Performance Optimization**
- Cache frequent searches
- Use connection pooling
- Monitor query performance

## 🤝 Contributing

1. **Fork** the repository
2. **Create** feature branch
3. **Test** thoroughly
4. **Submit** pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Email**: support@yourproject.com

---

**Built with ❤️ using Supabase + OpenAI + Python**
