"use client";

import { AgentState } from "@/lib/state";

interface TaskAllocationProps {
  conversation: string;
  proposedAllocations?: {
    taskName: string;
    assignedTo: string;
    reason: string;
  }[];
  onApprove?: (allocations: TaskAllocationProps['proposedAllocations']) => void;
  onReject?: () => void;
}

export function TaskAllocation({ 
  conversation, 
  proposedAllocations, 
  onApprove, 
  onReject 
}: TaskAllocationProps) {
  return (
    <div className="bg-white/10 rounded-xl p-6 border border-white/10 mb-4">
      <h3 className="text-xl font-semibold text-white mb-4">Task Allocation Analysis</h3>
      
      <div className="mb-4">
        <h4 className="text-sm font-medium text-gray-200 mb-2">Conversation:</h4>
        <div className="bg-white/5 rounded-lg p-4 text-sm text-gray-300 whitespace-pre-wrap max-h-48 overflow-y-auto">
          {conversation}
        </div>
      </div>

      {proposedAllocations && proposedAllocations.length > 0 && (
        <div className="mb-4">
          <h4 className="text-sm font-medium text-gray-200 mb-2">Proposed Allocations:</h4>
          <div className="space-y-2">
            {proposedAllocations.map((allocation, index) => (
              <div key={index} className="bg-white/5 rounded-lg p-3">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="text-white font-medium">{allocation.taskName}</div>
                    <div className="text-gray-300 text-sm mt-1">→ {allocation.assignedTo}</div>
                    <div className="text-gray-400 text-xs mt-1">{allocation.reason}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {proposedAllocations && (
        <div className="flex gap-3">
          <button
            onClick={() => onApprove?.(proposedAllocations)}
            className="px-4 py-2 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
          >
            Approve Allocations
          </button>
          <button
            onClick={onReject}
            className="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors"
          >
            Reject
          </button>
        </div>
      )}
    </div>
  );
}

