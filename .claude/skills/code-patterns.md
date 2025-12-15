---
description: GenAI code pattern recognition and framework detection guide
---

# GenAI Code Patterns Recognition Guide

## Overview

This guide helps identify GenAI frameworks, patterns, and architectures in codebases for accurate analysis and validation planning.

---

## Framework Detection Patterns

### 1. LangChain

**Import Signatures:**
```python
from langchain import *
from langchain_core import *
from langchain_community import *
from langchain_anthropic import ChatAnthropic
from langchain.chains import RetrievalQA, LLMChain
from langchain.agents import initialize_agent, AgentExecutor
from langchain.vectorstores import Chroma, FAISS
from langchain.retrievers import *
```

**Key Patterns:**
- `Chain` classes (RetrievalQA, LLMChain, SequentialChain)
- `Agent` initialization (initialize_agent, create_*_agent)
- `VectorStore` usage (Chroma, FAISS, Pinecone)
- `Retriever` patterns
- `Memory` classes (ConversationBufferMemory)
- `Tools` for agents

**Example Code:**
```python
from langchain.chains import RetrievalQA
from langchain_anthropic import ChatAnthropic

llm = ChatAnthropic(model="claude-sonnet-4")
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectorstore.as_retriever()
)
```

**Detection Strategy:**
1. Search for `from langchain` imports
2. Look for Chain/Agent/Retriever classes
3. Identify vectorstore usage
4. Map workflow connections

---

### 2. LangGraph

**Import Signatures:**
```python
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor
```

**Key Patterns:**
- `StateGraph` definition
- `.add_node()` calls
- `.add_edge()` or `.add_conditional_edges()`
- `.compile()` to create workflow
- State management (TypedDict)

**Example Code:**
```python
from langgraph.graph import StateGraph, END

workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("action", call_tool)
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("action", "agent")
workflow.set_entry_point("agent")

app = workflow.compile()
```

**Detection Strategy:**
1. Search for `langgraph.graph` imports
2. Identify StateGraph instances
3. Map nodes and edges
4. Trace state flow

---

### 3. Semantic Kernel

**Import Signatures:**
```python
import semantic_kernel
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import *
from semantic_kernel.functions import kernel_function
```

**Key Patterns:**
- `Kernel` initialization
- `@kernel_function` decorator
- Plugin registration
- Planner usage

**Example Code:**
```python
from semantic_kernel import Kernel

kernel = Kernel()
kernel.add_plugin(MyPlugin(), plugin_name="my_plugin")

result = await kernel.invoke(
    function_name="my_function",
    plugin_name="my_plugin"
)
```

**Detection Strategy:**
1. Search for `semantic_kernel` imports
2. Look for Kernel instances
3. Identify plugin definitions
4. Map function calls

---

### 4. OpenAI Direct

**Import Signatures:**
```python
import openai
from openai import OpenAI, AsyncOpenAI
```

**Key Patterns:**
- `client.chat.completions.create()` calls
- Function/tool definitions
- Streaming responses
- Direct API calls (no framework abstraction)

**Example Code:**
```python
from openai import OpenAI

client = OpenAI(api_key="...")

response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}],
    tools=[{
        "type": "function",
        "function": {...}
    }]
)
```

**Detection Strategy:**
1. Search for `from openai import` or `import openai`
2. Look for `.chat.completions.create()` calls
3. Identify tool/function definitions
4. Track response handling

---

### 5. Anthropic Claude Direct

**Import Signatures:**
```python
import anthropic
from anthropic import Anthropic, AsyncAnthropic
```

**Key Patterns:**
- `client.messages.create()` calls
- Tool use pattern
- System prompts
- Streaming

**Example Code:**
```python
from anthropic import Anthropic

client = Anthropic(api_key="...")

message = client.messages.create(
    model="claude-sonnet-4",
    max_tokens=1024,
    system="You are a helpful assistant",
    messages=[{"role": "user", "content": "Hello"}],
    tools=[{
        "name": "get_weather",
        "description": "Get weather",
        "input_schema": {...}
    }]
)
```

**Detection Strategy:**
1. Search for `from anthropic import`
2. Look for `.messages.create()` calls
3. Identify tool definitions
4. Track multi-turn conversations

---

### 6. Custom Frameworks

**Common Patterns:**
- Custom orchestration classes
- REST API calls to LLM endpoints
- Manual prompt templates
- Custom tool/function calling logic

**Detection Strategy:**
1. Search for HTTP calls to LLM endpoints:
   - `/v1/chat/completions`
   - `/v1/completions`
   - `/v1/embeddings`
2. Look for custom Agent/Chain classes
3. Identify prompt template systems
4. Map custom workflow logic

---

## Agentic Workflow Indicators

### 1. Multi-Step Reasoning

**Patterns to detect:**
```python
# Loop with LLM calls
for step in steps:
    response = llm.invoke(step)
    # Process response
    next_step = determine_next(response)

# Recursive planning
def plan_and_execute(goal):
    plan = llm.create_plan(goal)
    for task in plan:
        result = execute(task)
        if not success(result):
            replan()
```

**Indicators:**
- Loops containing LLM calls
- Recursive function patterns
- Multi-turn conversation management
- Step tracking variables

---

### 2. Tool/Function Calling

**Patterns to detect:**
```python
# Tool definition
tools = [
    {
        "name": "search",
        "description": "Search the web",
        "parameters": {...}
    }
]

# Tool execution
if response.tool_calls:
    for tool_call in response.tool_calls:
        result = execute_tool(tool_call.name, tool_call.args)
```

**Indicators:**
- Tool/function definitions (list or dict)
- Tool execution logic
- Parameter validation
- Result handling

---

### 3. State Management

**Patterns to detect:**
```python
# Conversation state
class ConversationState:
    messages: List[Message]
    context: Dict
    user_intent: str

# State updates
state.messages.append(new_message)
state.context.update(extracted_info)
```

**Indicators:**
- State classes or dicts
- Message history tracking
- Context accumulation
- State persistence

---

### 4. Agent Handoffs

**Patterns to detect:**
```python
# Router pattern
if intent == "customer_service":
    agent = CustomerServiceAgent()
elif intent == "technical":
    agent = TechnicalAgent()

result = agent.handle(query)

# Sequential handoff
result1 = agent1.process(query)
result2 = agent2.process(result1)
```

**Indicators:**
- Conditional agent selection
- Agent registry/factory
- Result passing between agents
- Routing logic

---

## RAG Component Detection

### 1. Embedding Generation

**Patterns:**
```python
# OpenAI embeddings
from openai import OpenAI
embeddings = client.embeddings.create(
    model="text-embedding-ada-002",
    input=text
)

# LangChain embeddings
from langchain.embeddings import OpenAIEmbeddings
embeddings = OpenAIEmbeddings()
vectors = embeddings.embed_documents([text])
```

**Indicators:**
- Embedding model initialization
- `.embed_documents()` or `.embed_query()` calls
- Embedding API calls

---

### 2. Vector Store Usage

**Patterns:**
```python
# Chroma
from langchain.vectorstores import Chroma
vectorstore = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings
)

# FAISS
from langchain.vectorstores import FAISS
vectorstore = FAISS.from_documents(documents, embeddings)

# Pinecone
import pinecone
index = pinecone.Index("my-index")
```

**Indicators:**
- VectorStore initialization
- Similarity search calls
- Index persistence
- Collection management

---

### 3. Retrieval Logic

**Patterns:**
```python
# Basic retrieval
docs = vectorstore.similarity_search(query, k=5)

# Retriever with filters
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 5, "filter": {"source": "docs"}}
)

# Custom retrieval
def retrieve(query):
    # Embedding
    query_vector = embeddings.embed_query(query)
    # Search
    results = vectorstore.similarity_search_by_vector(query_vector)
    # Reranking
    ranked = rerank(results, query)
    return ranked[:k]
```

**Indicators:**
- `.similarity_search()` calls
- `.as_retriever()` usage
- Custom retrieval functions
- Reranking logic

---

### 4. RAG Chain Construction

**Patterns:**
```python
# LangChain RAG
from langchain.chains import RetrievalQA

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",  # or "map_reduce", "refine"
    retriever=retriever
)

# Custom RAG
def rag_pipeline(query):
    # Retrieve
    docs = vectorstore.similarity_search(query)
    # Format context
    context = "\n".join([doc.page_content for doc in docs])
    # Generate
    prompt = f"Context: {context}\n\nQuestion: {query}"
    answer = llm.invoke(prompt)
    return answer
```

**Indicators:**
- RetrievalQA or similar chains
- Manual retrieval + generation
- Context formatting
- Prompt construction with retrieved docs

---

## Guardrail Detection

### 1. PII Detection

**Patterns:**
```python
# Presidio
from presidio_analyzer import AnalyzerEngine
analyzer = AnalyzerEngine()
results = analyzer.analyze(text, entities=["PERSON", "EMAIL"])

# Custom regex
import re
pii_patterns = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"
}
```

**Indicators:**
- PII detection libraries (Presidio, SpaCy)
- Regex patterns for PII
- Entity recognition
- Redaction logic

---

### 2. Content Moderation

**Patterns:**
```python
# OpenAI Moderation
response = client.moderations.create(input=text)
if response.results[0].flagged:
    # Handle harmful content

# Custom filtering
harmful_keywords = ["bad_word1", "bad_word2"]
if any(keyword in text.lower() for keyword in harmful_keywords):
    # Block or filter
```

**Indicators:**
- Moderation API calls
- Keyword filtering
- Classification models
- Content scoring

---

### 3. Input/Output Validation

**Patterns:**
```python
# Input validation
def validate_input(user_input):
    if len(user_input) > MAX_LENGTH:
        raise ValueError("Input too long")
    if contains_sql_injection(user_input):
        raise SecurityError("Invalid input")

# Output validation
def validate_output(llm_output, context):
    if not is_grounded(llm_output, context):
        return "I don't have enough information"
    if contains_pii(llm_output):
        return redact_pii(llm_output)
```

**Indicators:**
- Input length checks
- Injection attack detection
- Output groundedness checking
- PII filtering in outputs

---

## Analysis Workflow

### Step 1: Framework Detection
1. Scan imports
2. Identify primary framework
3. Note framework version
4. List dependencies

### Step 2: Component Identification
1. LLM calls (direct or via framework)
2. Embedding generation
3. Vector stores
4. Retrievers
5. Tools/functions
6. Guardrails

### Step 3: Workflow Mapping
1. Entry points (API routes, CLI commands)
2. Data flow (input → processing → output)
3. Control flow (conditionals, loops, handoffs)
4. State management

### Step 4: Pattern Classification
1. System type (Chatbot/RAG/Agentic/Guardrail)
2. Agentic capabilities (tool use, multi-step, etc.)
3. Safety mechanisms
4. Performance optimizations

---

## Example: Complete Code Analysis

### Input Code:
```python
from langchain.chains import RetrievalQA
from langchain_anthropic import ChatAnthropic
from langchain.vectorstores import Chroma
from presidio_analyzer import AnalyzerEngine

class SecureRAGChatbot:
    def __init__(self):
        self.llm = ChatAnthropic(model="claude-sonnet-4")
        self.vectorstore = Chroma(persist_directory="./db")
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 5})
        )
        self.pii_analyzer = AnalyzerEngine()

    def query(self, user_input):
        # PII check
        pii_results = self.pii_analyzer.analyze(user_input)
        if pii_results:
            return "Please remove personal information"

        # RAG query
        answer = self.qa_chain.run(user_input)

        # Output PII check
        output_pii = self.pii_analyzer.analyze(answer)
        if output_pii:
            answer = self.redact_pii(answer, output_pii)

        return answer
```

### Analysis Output:
```markdown
**Framework:** LangChain
**System Type:** RAG with Guardrails
**LLM:** Claude Sonnet 4 (Anthropic)
**Vector Store:** Chroma (local)
**Retrieval:** Top-5 similarity search

**Components Detected:**
1. RAG Chain (RetrievalQA)
2. PII Detection (Presidio)
3. Input/Output validation

**Safety Mechanisms:**
- Input PII filtering
- Output PII redaction

**Evaluation Hook Points:**
1. Pre-retrieval (after PII check)
2. Post-retrieval (before LLM)
3. Post-generation (before output PII check)
```

---

**Remember:** Accurate framework detection is critical for targeted validation!
