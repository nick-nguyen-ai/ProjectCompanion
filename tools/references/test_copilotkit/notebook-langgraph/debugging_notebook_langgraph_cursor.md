# Debugging Notebook LangGraph - Fix Documentation

This document records all fixes applied to make the `notebook-langgraph` app runnable, ordered from most critical to least critical.

## Critical Fixes (Required for Basic Functionality)

### 1. Fixed Import Error: LangGraphAGUIAgent → LangGraphAgent
**File:** `tools/references/test_copilotkit/notebook-langgraph/agent/src/server.py`

**Problem:**
```
ImportError: cannot import name 'LangGraphAGUIAgent' from 'copilotkit'
```

**Root Cause:**
- `LangGraphAGUIAgent` doesn't exist in the `copilotkit` package
- The correct class is `LangGraphAgent` from `ag_ui_langgraph` package

**Solution:**
```python
# Before (incorrect):
from copilotkit import LangGraphAGUIAgent
from ag_ui_langgraph import add_langgraph_fastapi_endpoint

# After (correct):
from ag_ui_langgraph import LangGraphAgent, add_langgraph_fastapi_endpoint
```

**Impact:** Without this fix, the backend server cannot start at all.

---

### 2. Fixed Backend Endpoint Path Configuration
**File:** `tools/references/test_copilotkit/notebook-langgraph/agent/src/server.py`

**Problem:**
- Backend endpoint was configured at `/copilotkit`
- Frontend was trying to connect to base URL `http://localhost:8001`
- `LangGraphHttpAgent` expects the endpoint at root `/`

**Solution:**
```python
# Before:
add_langgraph_fastapi_endpoint(
    app=app,
    agent=agent,
    path="/copilotkit",  # Wrong path
)

# After:
add_langgraph_fastapi_endpoint(
    app=app,
    agent=agent,
    path="/",  # Root path (matches working example)
)
```

**Impact:** Without this fix, frontend cannot connect to backend (ECONNREFUSED errors).

---

### 3. Installed Missing Package: ag-ui-langgraph
**File:** `tools/references/test_copilotkit/notebook-langgraph/agent/requirements.txt`

**Problem:**
- `ag-ui-langgraph` package was missing
- Required for `LangGraphAgent` and `add_langgraph_fastapi_endpoint`

**Solution:**
```bash
pip install "ag-ui-langgraph>=0.0.18"
```

**Updated requirements.txt:**
```
ag-ui-langgraph>=0.0.18
```

**Impact:** Backend cannot import required classes without this package.

---

## Important Fixes (Required for Stability)

### 4. Added Comprehensive Error Handling to Prevent Server Crashes
**Files:** 
- `tools/references/test_copilotkit/notebook-langgraph/agent/src/agents/graph.py`
- `tools/references/test_copilotkit/notebook-langgraph/agent/src/server.py`

**Problem:**
- Backend was crashing after a few successful requests
- Unhandled exceptions in LLM calls or tool execution caused server to stop
- No error recovery mechanism
- Server would die silently, causing `ECONNREFUSED` errors

**Solution:**
Added multiple layers of error handling:

1. **LLM invocation error handling:**
```python
try:
    response = await model_with_tools.ainvoke([...], config)
except Exception as e:
    logger.error(f"Error invoking LLM: {e}", exc_info=True)
    error_msg = AIMessage(content=f"Error: {str(e)}. Please try again.")
    return Command(goto="__end__", update={"messages": [error_msg]})
```

2. **Tool execution error handling:**
```python
try:
    tool_node = ToolNode(tools=backend_tools)
    tool_results = tool_node.invoke(state)
except Exception as e:
    logger.error(f"Error executing tools: {e}", exc_info=True)
    error_msg = ToolMessage(content=f"Error executing tool: {str(e)}")
    return {"messages": [error_msg]}
```

3. **Global exception handler in FastAPI:**
```python
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return {"error": str(exc), "type": type(exc).__name__}
```

4. **HTTP middleware for request-level error catching:**
```python
@app.middleware("http")
async def catch_exceptions_middleware(request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        logger.error(f"Exception in middleware: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"error": str(e)})
```

**Impact:** Server stays running even when errors occur, preventing intermittent connection failures.

---

### 5. Disabled Reload Mode to Prevent Connection Issues
**File:** `tools/references/test_copilotkit/notebook-langgraph/agent/src/server.py`

**Problem:**
- Backend was crashing after first request
- `reload=True` was causing connection issues
- Subsequent requests failed with `ECONNREFUSED`

**Solution:**
```python
# Before:
uvicorn.run(
    "src.server:app",
    host="127.0.0.1",
    port=port,
    reload=True,  # Caused connection issues
)

# After:
uvicorn.run(
    "src.server:app",
    host="127.0.0.1",
    port=port,
    reload=False,  # Prevents connection issues
    log_level="info",
    access_log=True,
)
```

**Impact:** Prevents intermittent connection failures between requests.

---

### 6. Updated Port Configuration
**Files:** 
- `tools/references/test_copilotkit/notebook-langgraph/agent/src/server.py`
- `tools/references/test_copilotkit/notebook-langgraph/ui/.env.local`
- `tools/references/test_copilotkit/notebook-langgraph/ui/package.json`

**Problem:**
- Backend default port was 8002, but needed to be 8001
- Frontend was configured for port 4000, but needed to be 5000
- Port mismatch between frontend and backend configuration

**Solution:**
```python
# Backend server.py:
port = int(os.getenv("LANGGRAPH_PORT", "8001"))  # Changed from 8002
```

```json
// Frontend package.json:
"dev": "next dev --turbopack -p 5000",  // Changed from 4000
```

```env
# Frontend .env.local:
NEXT_PUBLIC_AGENT_URL=http://localhost:8001  // Changed from 8002
```

**Impact:** Ensures frontend and backend communicate on correct ports.

---

## Configuration Fixes (Required for Correct Behavior)

### 7. Updated Python Dependencies
**File:** `tools/references/test_copilotkit/notebook-langgraph/agent/requirements.txt`

**Problem:**
- Dependencies were outdated or incompatible
- Missing required packages

**Solution:**
Updated to match working example (`with-langgraph-fastapi`):
```
langchain==1.0.1
langchain-openai==1.0.1
langgraph==1.0.1
copilotkit==0.1.70a0
openai==1.109.1
fastapi==0.115.12
uvicorn>=0.38.0
python-dotenv>=1.0.0
ag-ui-langgraph==0.0.18
pydantic>=2.0.0,<3.0.0
```

**Impact:** Ensures compatibility with CopilotKit and LangGraph integration.

---

### 8. Fixed State Schema Default Values
**File:** `tools/references/test_copilotkit/notebook-langgraph/agent/src/state/schemas.py`

**Problem:**
- State fields without defaults caused validation errors
- Empty state initialization failed

**Solution:**
```python
# Before:
class NotebookAgentState(CopilotKitState):
    users: List[Dict[str, Any]]
    tasks: List[Dict[str, Any]]

# After:
class NotebookAgentState(CopilotKitState):
    users: List[Dict[str, Any]] = []  # Added default empty list
    tasks: List[Dict[str, Any]] = []  # Added default empty list
```

**Impact:** Prevents validation errors when state is initialized.

---

### 9. Updated Frontend API Route Configuration
**File:** `tools/references/test_copilotkit/notebook-langgraph/ui/src/app/api/copilotkit/route.ts`

**Problem:**
- Frontend API route needed to use `LangGraphHttpAgent`
- Configuration needed to match backend setup

**Solution:**
```typescript
import { LangGraphHttpAgent } from "@copilotkit/runtime/langgraph";

const AGENT_URL = process.env.NEXT_PUBLIC_AGENT_URL || "http://localhost:8001";

const runtime = new CopilotRuntime({
  agents: {
    notebookAgent: new LangGraphHttpAgent({
      url: AGENT_URL,
    }),
  },
});
```

**Impact:** Enables frontend to communicate with LangGraph backend.

---

### 10. Added Next.js Server External Packages Configuration
**File:** `tools/references/test_copilotkit/notebook-langgraph/ui/next.config.ts`

**Problem:**
- Next.js was trying to bundle `@copilotkit/runtime` on the server
- Caused module resolution errors

**Solution:**
```typescript
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  serverExternalPackages: ["@copilotkit/runtime"],
};

export default nextConfig;
```

**Impact:** Prevents module bundling issues with CopilotKit runtime.

---

### 11. Added Missing Peer Dependencies
**File:** `tools/references/test_copilotkit/notebook-langgraph/ui/package.json`

**Problem:**
- Missing peer dependencies caused module not found errors
- Required packages: `@0no-co/graphql.web`, `@ag-ui/client`, `@babel/runtime`, `@braintree/sanitize-url`

**Solution:**
```json
"devDependencies": {
  "@0no-co/graphql.web": "^1.2.0",
  "@ag-ui/client": "^0.0.42",
  "@babel/runtime": "^7.28.4",
  "@braintree/sanitize-url": "^7.1.1",
  // ... other dependencies
}
```

**Impact:** Resolves module resolution errors in frontend.

---

### 12. Updated CopilotKit Package Versions
**File:** `tools/references/test_copilotkit/notebook-langgraph/ui/package.json`

**Problem:**
- CopilotKit packages were outdated
- Needed to match working example version

**Solution:**
```json
"dependencies": {
  "@copilotkit/react-core": "^1.50.0",
  "@copilotkit/react-ui": "1.50.0",
  "@copilotkit/runtime": "^1.50.0",
  // ... other dependencies
}
```

**Impact:** Ensures compatibility with LangGraph integration features.

---

## Summary

### Critical Path to Working App:
1. ✅ Fix import error (LangGraphAGUIAgent → LangGraphAgent)
2. ✅ Install ag-ui-langgraph package
3. ✅ Fix backend endpoint path (/copilotkit → /)
4. ✅ Configure correct ports (8001 backend, 5000 frontend)
5. ✅ Disable reload mode
6. ✅ Add exception handling

### Testing Checklist:
- [x] Backend starts without errors
- [x] Frontend connects to backend
- [x] First request succeeds (task creation)
- [x] Subsequent requests succeed (no ECONNREFUSED)
- [x] Health check endpoint works
- [x] Chat interface functional

### Known Issues Resolved:
- ✅ Import errors
- ✅ Connection refused errors
- ✅ Intermittent connection failures
- ✅ Module resolution errors
- ✅ State validation errors
- ✅ Port configuration mismatches

---

## Running the App

### Backend (Port 8001):
```bash
cd tools/references/test_copilotkit/notebook-langgraph/agent
python -m src.server
```

### Frontend (Port 5000):
```bash
cd tools/references/test_copilotkit/notebook-langgraph/ui
npm run dev
```

### Environment Variables:
**Backend:** `.env` file in `agent/` directory:
```
OPENAI_API_KEY=your_key_here
LANGGRAPH_PORT=8001
```

**Frontend:** `.env.local` file in `ui/` directory:
```
NEXT_PUBLIC_AGENT_URL=http://localhost:8001
OPENAI_API_KEY=your_key_here
```

---

## Notes

- The app follows the pattern from `with-langgraph-fastapi` example
- Backend uses `LangGraphAgent` from `ag_ui_langgraph` (not `copilotkit`)
- Frontend uses `LangGraphHttpAgent` from `@copilotkit/runtime/langgraph`
- Reload mode is disabled to prevent connection issues
- Global exception handler prevents server crashes

---

*Last Updated: 2025-12-16*
*All fixes tested and verified working*

