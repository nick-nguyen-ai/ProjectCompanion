# CopilotKit Generative UI Integration Plan

## Analysis Summary

**Current State:**
- CopilotKit packages already installed (`@copilotkit/react-core`, `@copilotkit/react-ui`, `@copilotkit/runtime`)
- `CopilotProvider` component exists but is **not used** in `layout.tsx`
- Mock `ChatPanel` component with no real AI integration
- No API route for CopilotKit runtime (`/api/copilotkit`)
- Existing UI components (dashboard, graph, reports, etc.) are static

**CopilotKit Capabilities:**
- **Generative UI**: Agents can render custom UI components dynamically using `useCopilotAction` with `render` prop
- **Frontend Actions**: Agents can call functions that update application state and UI
- **Chat Components**: `CopilotSidebar`, `CopilotPopup`, `CopilotChat` for chat interfaces
- **Context Awareness**: `useCopilotReadable` provides app state to agents
- **Agent State Rendering**: `useCoAgentStateRender` for visualizing agent progress

## Recommended Strategy: **Incremental Integration** (Not Full Replacement)

### Why Not Replace Everything?
1. **Existing UI is well-structured** - The dashboard, graph visualization, and other components are functional
2. **CopilotKit is designed for incremental adoption** - It works alongside existing React components
3. **Lower risk** - Gradual integration allows testing and refinement
4. **Better control** - You maintain full control over styling and behavior

### Integration Approach

#### Phase 1: Setup CopilotKit Infrastructure
1. **Create API Route** (`app/api/copilotkit/route.ts`)
   - Set up CopilotKit runtime endpoint
   - Configure agent/LLM connection
   - Handle chat requests

2. **Integrate CopilotProvider**
   - Wrap app in `layout.tsx` with `CopilotProvider`
   - Configure runtime URL and any necessary settings

#### Phase 2: Replace ChatPanel with CopilotKit Chat
1. **Replace Mock ChatPanel**
   - Remove current `ChatPanel.tsx` mock implementation
   - Use `CopilotSidebar` or `CopilotPopup` from `@copilotkit/react-ui`
   - Position it similarly to current chat (floating button → sidebar)

2. **Customize Chat Appearance**
   - Use CopilotKit's customization options to match existing design
   - Custom components for messages, input, etc. if needed

#### Phase 3: Add Generative UI Capabilities
1. **Create Frontend Actions for UI Updates**
   - Use `useCopilotAction` hook in relevant components
   - Actions that can update:
     - Dashboard stats (`app/page.tsx`)
     - Graph nodes/edges (`app/graph/page.tsx`)
     - Report content (`app/reports/page.tsx`)
     - Issue status (`app/issues/page.tsx`)
     - Task assignments (`app/tasks/page.tsx`)

2. **Example Actions to Implement:**
   ```typescript
   // Update dashboard stat
   useCopilotAction({
     name: "updateValidationCoverage",
     description: "Update the validation coverage percentage",
     parameters: [{ name: "percentage", type: "number" }],
     handler: ({ percentage }) => {
       // Update state that drives the dashboard
     },
     render: ({ status, args }) => {
       // Show visual feedback during update
     }
   });
   
   // Update graph node
   useCopilotAction({
     name: "highlightGraphNode",
     description: "Highlight a specific node in the agent graph",
     parameters: [{ name: "nodeId", type: "string" }],
     render: ({ args }) => {
       // Render custom component showing highlighted node
     }
   });
   ```

#### Phase 4: Add Context Awareness
1. **Provide App State to Agents**
   - Use `useCopilotReadable` in key components:
     - Dashboard stats
     - Current project state
     - Active issues
     - Recent activity

2. **Enable Agents to Understand Current UI State**
   - Agents can read current values and make informed updates

## Implementation Files

### Files to Create:
- `app/api/copilotkit/route.ts` - CopilotKit runtime API endpoint
- `app/hooks/useDashboardActions.ts` - Actions for dashboard updates
- `app/hooks/useGraphActions.ts` - Actions for graph manipulation
- `app/hooks/useReportActions.ts` - Actions for report generation/editing

### Files to Modify:
- `app/layout.tsx` - Add CopilotProvider wrapper
- `app/components/Chat/ChatPanel.tsx` - Replace with CopilotKit component OR remove if using CopilotSidebar
- `app/page.tsx` - Add `useCopilotReadable` and `useCopilotAction` hooks
- `app/graph/page.tsx` - Add graph manipulation actions
- `app/reports/page.tsx` - Add report generation actions
- `app/providers.tsx` - Update CopilotProvider configuration

### Files to Keep As-Is:
- Most existing UI components remain unchanged
- Only add hooks to components that need Generative UI capabilities

## Architecture Diagram

```
┌─────────────────────────────────────────┐
│         Next.js App (layout.tsx)         │
│  ┌─────────────────────────────────────┐  │
│  │    CopilotProvider (Wrapper)       │  │
│  │  ┌───────────────────────────────┐│  │
│  │  │  Existing UI Components      ││  │
│  │  │  - Dashboard (page.tsx)       ││  │
│  │  │  - Graph (graph/page.tsx)    ││  │
│  │  │  - Reports (reports/page.tsx) ││  │
│  │  │  + useCopilotAction hooks      ││  │
│  │  │  + useCopilotReadable hooks    ││  │
│  │  └───────────────────────────────┘│  │
│  │  ┌───────────────────────────────┐│  │
│  │  │  CopilotSidebar/Popup          ││  │
│  │  │  (Replaces ChatPanel)          ││  │
│  │  └───────────────────────────────┘│  │
│  └─────────────────────────────────────┘  │
└─────────────────────────────────────────┘
           │                    │
           │                    │
    ┌──────▼──────┐    ┌────────▼────────┐
    │ API Route   │    │  Agent/LLM      │
    │ /api/       │◄───┤  Backend        │
    │ copilotkit  │    │  (Runtime)      │
    └─────────────┘    └─────────────────┘
```

## Key Decisions

1. **Use CopilotSidebar vs CopilotPopup**: 
   - Recommendation: `CopilotSidebar` - matches current chat panel UX better

2. **Backend Agent Framework**:
   - Need to decide: Direct LLM, LangGraph, CrewAI, or other?
   - For MVP: Start with direct LLM, upgrade to agent framework later

3. **Generative UI Scope**:
   - Start with dashboard stats and graph highlighting
   - Expand to reports, issues, tasks incrementally

## Benefits of This Approach

1. **Minimal Disruption**: Existing code mostly unchanged
2. **Progressive Enhancement**: Add Generative UI features incrementally
3. **Maintainability**: Clear separation between CopilotKit integration and core UI
4. **Flexibility**: Can customize CopilotKit components to match design
5. **Testability**: Can test Generative UI features independently

## Next Steps After Integration

1. Create backend agent/LLM service
2. Define action schemas for each UI update type
3. Implement error handling and loading states
4. Add user feedback for Generative UI updates
5. Test agent interactions with real project data

