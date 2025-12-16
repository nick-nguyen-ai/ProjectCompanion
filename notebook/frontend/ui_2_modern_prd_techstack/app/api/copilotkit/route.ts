import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { LangGraphHttpAgent } from "@copilotkit/runtime/langgraph";
import { NextRequest } from "next/server";

// Get agent URL from environment variable
// For CopilotKitSDK backend, LangGraphHttpAgent expects the base URL
// The backend exposes /copilotkit endpoint via CopilotKitSDK
const AGENT_URL = process.env.NEXT_PUBLIC_AGENT_URL || "http://localhost:8123";

// Use empty adapter since we're using LangGraph backend
const serviceAdapter = new ExperimentalEmptyAdapter();

// Create CopilotRuntime with LangGraphHttpAgent
// LangGraphHttpAgent connects to LangGraph native API endpoints
// CopilotKitSDK with add_fastapi_endpoint should expose these
const runtime = new CopilotRuntime({
  agents: {
    taskAgent: new LangGraphHttpAgent({
      url: AGENT_URL,  // Points to backend base URL
    }),
  },
});

export const POST = async (req: NextRequest) => {
  // #region agent log
  fetch('http://127.0.0.1:7242/ingest/aeec13a3-914e-4600-95e4-c556b45e17eb',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'route.ts:25',message:'CopilotKit route called',data:{agentUrl:AGENT_URL,agentName:'taskAgent'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
  // #endregion
  
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit",
  });

  try {
    // #region agent log
    const requestBody = await req.clone().json().catch(()=>({}));
    fetch('http://127.0.0.1:7242/ingest/aeec13a3-914e-4600-95e4-c556b45e17eb',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'route.ts:35',message:'Request received',data:{method:req.method,url:req.url,bodyKeys:Object.keys(requestBody)},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
    // #endregion
    
    const response = await handleRequest(req);
    
    // #region agent log
    fetch('http://127.0.0.1:7242/ingest/aeec13a3-914e-4600-95e4-c556b45e17eb',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'route.ts:42',message:'Response generated',data:{status:response.status},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{});
    // #endregion
    
    return response;
  } catch (error: any) {
    // #region agent log
    fetch('http://127.0.0.1:7242/ingest/aeec13a3-914e-4600-95e4-c556b45e17eb',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'route.ts:48',message:'Error in route handler',data:{error:error?.message,stack:error?.stack},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{});
    // #endregion
    throw error;
  }
};

