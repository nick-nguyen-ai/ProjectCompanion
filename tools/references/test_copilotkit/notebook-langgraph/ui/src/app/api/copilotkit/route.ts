import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { LangGraphHttpAgent } from "@copilotkit/runtime/langgraph";
import { NextRequest } from "next/server";

// Get agent URL from environment variable
// LangGraphHttpAgent expects the base URL (without /copilotkit path)
const AGENT_URL = process.env.NEXT_PUBLIC_AGENT_URL || "http://localhost:8001";

// Use empty adapter since we're using LangGraph backend
const serviceAdapter = new ExperimentalEmptyAdapter();

// Create CopilotRuntime with LangGraphHttpAgent
const runtime = new CopilotRuntime({
  agents: {
    notebookAgent: new LangGraphHttpAgent({
      url: AGENT_URL,
    }),
  },
});

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit",
  });

  return handleRequest(req);
};

