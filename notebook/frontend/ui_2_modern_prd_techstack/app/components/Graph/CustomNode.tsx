import { Handle, Position, NodeProps } from '@xyflow/react';
import React from 'react';

export default function CustomNode({ data }: NodeProps) {
    return (
        // Override position absolute from css
        <div
            className={`graph-node ${data.isActive ? 'active' : ''}`}
            style={{ position: 'relative', transform: 'none', minWidth: '160px', justifyContent: 'center' }}
        >
            <Handle
                type="target"
                position={Position.Top}
                style={{ background: '#cbd5e1', width: '8px', height: '8px', top: '-5px' }}
            />

            <span className="node-icon">{data.icon as React.ReactNode}</span>
            {data.label as string}

            <Handle
                type="source"
                position={Position.Bottom}
                style={{ background: '#cbd5e1', width: '8px', height: '8px', bottom: '-5px' }}
            />
        </div>
    );
}
