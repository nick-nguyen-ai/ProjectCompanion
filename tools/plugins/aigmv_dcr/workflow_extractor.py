"""
Workflow Extractor - Extract and analyze agentic workflows from code

Identifies and maps:
- Reasoning loops (ReAct, CoT, etc.)
- Tool usage patterns
- State transitions
- Multi-agent interactions
- Decision trees
- Workflow graphs
"""

import ast
import logging
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum

logger = logging.getLogger(__name__)


class WorkflowType(Enum):
    """Types of agentic workflows"""
    REACT = "react"  # Reasoning + Acting
    CHAIN_OF_THOUGHT = "chain_of_thought"
    TOOL_CALLING = "tool_calling"
    STATE_MACHINE = "state_machine"
    MULTI_AGENT = "multi_agent"
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    LOOP = "loop"
    UNKNOWN = "unknown"


@dataclass
class WorkflowNode:
    """A node in the workflow graph"""
    id: str
    node_type: str  # "llm_call", "tool", "decision", "state"
    name: str
    location: str  # file:line
    details: Dict[str, Any] = field(default_factory=dict)
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)


@dataclass
class WorkflowEdge:
    """An edge (transition) in the workflow graph"""
    from_node: str
    to_node: str
    condition: Optional[str] = None
    edge_type: str = "sequential"  # "sequential", "conditional", "loop"


@dataclass
class WorkflowGraph:
    """A complete workflow graph"""
    name: str
    workflow_type: WorkflowType
    entry_point: str
    nodes: Dict[str, WorkflowNode] = field(default_factory=dict)
    edges: List[WorkflowEdge] = field(default_factory=list)
    tools: List[str] = field(default_factory=list)
    prompts: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "name": self.name,
            "type": self.workflow_type.value,
            "entry_point": self.entry_point,
            "nodes": {
                node_id: {
                    "type": node.node_type,
                    "name": node.name,
                    "location": node.location,
                    "inputs": node.inputs,
                    "outputs": node.outputs,
                }
                for node_id, node in self.nodes.items()
            },
            "edges": [
                {
                    "from": edge.from_node,
                    "to": edge.to_node,
                    "condition": edge.condition,
                    "type": edge.edge_type,
                }
                for edge in self.edges
            ],
            "tools": self.tools,
            "prompts": self.prompts,
            "statistics": {
                "node_count": len(self.nodes),
                "edge_count": len(self.edges),
                "tool_count": len(self.tools),
                "max_depth": self._calculate_max_depth(),
            }
        }

    def _calculate_max_depth(self) -> int:
        """Calculate maximum depth of workflow graph"""
        if not self.nodes or not self.entry_point:
            return 0

        # Simple BFS to find max depth
        visited = set()
        queue = [(self.entry_point, 0)]
        max_depth = 0

        while queue:
            node_id, depth = queue.pop(0)
            if node_id in visited:
                continue
            visited.add(node_id)
            max_depth = max(max_depth, depth)

            # Find outgoing edges
            for edge in self.edges:
                if edge.from_node == node_id and edge.to_node not in visited:
                    queue.append((edge.to_node, depth + 1))

        return max_depth

    def to_mermaid(self) -> str:
        """Generate Mermaid flowchart diagram"""
        lines = ["```mermaid", "graph TD"]

        # Add nodes
        for node_id, node in self.nodes.items():
            shape = self._get_mermaid_shape(node.node_type)
            label = node.name.replace('"', "'")
            lines.append(f'    {node_id}{shape[0]}"{label}"{shape[1]}')

        # Add edges
        for edge in self.edges:
            arrow = "-->>"  if edge.edge_type == "loop" else "-->"
            if edge.condition:
                condition = edge.condition.replace('"', "'")
                lines.append(f'    {edge.from_node} {arrow}|{condition}| {edge.to_node}')
            else:
                lines.append(f'    {edge.from_node} {arrow} {edge.to_node}')

        lines.append("```")
        return "\n".join(lines)

    def _get_mermaid_shape(self, node_type: str) -> Tuple[str, str]:
        """Get Mermaid shape syntax for node type"""
        shapes = {
            "llm_call": ("[", "]"),  # Rectangle
            "tool": ("[[", "]]"),  # Subroutine
            "decision": ("{", "}"),  # Diamond
            "state": ("[(", ")]"),  # Cylindrical (database)
            "start": ("([", "])"),  # Stadium
            "end": ("([", "])"),  # Stadium
        }
        return shapes.get(node_type, ("[", "]"))


@dataclass
class ExtractionResult:
    """Complete workflow extraction result"""
    workflows: List[WorkflowGraph] = field(default_factory=list)
    tool_definitions: Dict[str, Dict] = field(default_factory=dict)
    state_machines: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "workflows": [wf.to_dict() for wf in self.workflows],
            "tool_definitions": self.tool_definitions,
            "state_machines": self.state_machines,
            "summary": {
                "total_workflows": len(self.workflows),
                "workflow_types": list(set(wf.workflow_type.value for wf in self.workflows)),
                "total_tools": len(self.tool_definitions),
                "total_state_machines": len(self.state_machines),
            }
        }


class WorkflowExtractor(ast.NodeVisitor):
    """
    Extract agentic workflows from code

    Usage:
        extractor = WorkflowExtractor()
        result = extractor.extract(Path("/path/to/code"))

        for workflow in result.workflows:
            print(f"Workflow: {workflow.name} ({workflow.workflow_type.value})")
            print(workflow.to_mermaid())
    """

    def __init__(self):
        self.result = ExtractionResult()
        self.current_file: Optional[Path] = None
        self.current_workflow: Optional[WorkflowGraph] = None
        self.node_counter = 0

    def extract(self, root_path: Path) -> ExtractionResult:
        """Extract workflows from a codebase"""
        logger.info(f"Extracting workflows from: {root_path}")

        self.result = ExtractionResult()

        python_files = list(root_path.rglob("*.py"))
        for file_path in python_files:
            try:
                self._analyze_file(file_path)
            except Exception as e:
                logger.error(f"Failed to analyze {file_path}: {e}")

        logger.info(f"Extraction complete: {len(self.result.workflows)} workflows found")
        return self.result

    def _analyze_file(self, file_path: Path) -> None:
        """Analyze a single file for workflows"""
        self.current_file = file_path

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()

            tree = ast.parse(source, filename=str(file_path))
            self.visit(tree)

        except SyntaxError as e:
            logger.warning(f"Syntax error in {file_path}: {e}")
        except Exception as e:
            logger.error(f"Error analyzing {file_path}: {e}")

    # ===== AST Visitor Methods =====

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """Analyze function definitions for workflow patterns"""
        # Check if this function represents a workflow
        if self._is_workflow_function(node):
            workflow = self._extract_workflow_from_function(node)
            if workflow and len(workflow.nodes) > 0:
                self.result.workflows.append(workflow)

        # Check for tool definitions
        if self._is_tool_definition(node):
            self._extract_tool_definition(node)

        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Analyze class definitions for state machines and agents"""
        # Check for state machine patterns
        if self._is_state_machine(node):
            state_machine = self._extract_state_machine(node)
            if state_machine:
                self.result.state_machines.append(state_machine)

        self.generic_visit(node)

    # ===== Workflow Detection Methods =====

    def _is_workflow_function(self, node: ast.FunctionDef) -> bool:
        """Determine if a function represents a workflow"""
        # Check function name
        workflow_keywords = ["workflow", "agent", "run", "execute", "process", "pipeline"]
        if any(keyword in node.name.lower() for keyword in workflow_keywords):
            return True

        # Check for LLM calls + control flow
        has_llm_call = False
        has_control_flow = False

        for child in ast.walk(node):
            # Check for LLM-related calls
            if isinstance(child, ast.Call):
                func_name = self._get_call_name(child)
                if any(llm in func_name.lower() for llm in ["llm", "chat", "completion", "invoke", "run"]):
                    has_llm_call = True

            # Check for control flow
            if isinstance(child, (ast.While, ast.For, ast.If)):
                has_control_flow = True

        return has_llm_call and has_control_flow

    def _is_tool_definition(self, node: ast.FunctionDef) -> bool:
        """Determine if a function is a tool definition"""
        # Check decorators
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name):
                if decorator.id in ["tool", "function"]:
                    return True
            elif isinstance(decorator, ast.Call):
                func_name = self._get_call_name(decorator)
                if "tool" in func_name.lower():
                    return True

        # Check docstring for tool indicators
        docstring = ast.get_docstring(node)
        if docstring and any(keyword in docstring.lower() for keyword in ["tool", "function call"]):
            return True

        return False

    def _is_state_machine(self, node: ast.ClassDef) -> bool:
        """Determine if a class represents a state machine"""
        # Check for state-related attributes/methods
        state_indicators = ["state", "transition", "fsm", "machine"]
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                if any(indicator in item.name.lower() for indicator in state_indicators):
                    return True

        return False

    # ===== Workflow Extraction Methods =====

    def _extract_workflow_from_function(self, node: ast.FunctionDef) -> Optional[WorkflowGraph]:
        """Extract workflow graph from a function"""
        workflow_type = self._infer_workflow_type(node)

        workflow = WorkflowGraph(
            name=node.name,
            workflow_type=workflow_type,
            entry_point=f"start_{node.name}",
        )

        # Create start node
        start_node = WorkflowNode(
            id=f"start_{node.name}",
            node_type="start",
            name=f"Start: {node.name}",
            location=f"{self.current_file}:{node.lineno}",
        )
        workflow.nodes[start_node.id] = start_node

        # Analyze function body
        self.current_workflow = workflow
        self.node_counter = 0
        prev_node_id = start_node.id

        for stmt in node.body:
            node_id = self._process_statement(stmt, workflow)
            if node_id and prev_node_id:
                workflow.edges.append(WorkflowEdge(
                    from_node=prev_node_id,
                    to_node=node_id,
                ))
                prev_node_id = node_id

        # Create end node
        end_node = WorkflowNode(
            id=f"end_{node.name}",
            node_type="end",
            name=f"End: {node.name}",
            location=f"{self.current_file}:{node.end_lineno or node.lineno}",
        )
        workflow.nodes[end_node.id] = end_node

        if prev_node_id:
            workflow.edges.append(WorkflowEdge(
                from_node=prev_node_id,
                to_node=end_node.id,
            ))

        self.current_workflow = None
        return workflow

    def _process_statement(self, stmt: ast.AST, workflow: WorkflowGraph) -> Optional[str]:
        """Process a statement and add nodes/edges to workflow"""
        # Handle different statement types
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            return self._process_call(stmt.value, workflow)

        elif isinstance(stmt, ast.Assign):
            # Check if RHS is a call
            if isinstance(stmt.value, ast.Call):
                return self._process_call(stmt.value, workflow)

        elif isinstance(stmt, ast.If):
            return self._process_if(stmt, workflow)

        elif isinstance(stmt, (ast.While, ast.For)):
            return self._process_loop(stmt, workflow)

        return None

    def _process_call(self, call: ast.Call, workflow: WorkflowGraph) -> Optional[str]:
        """Process a function call and add node to workflow"""
        func_name = self._get_call_name(call)

        # Determine node type
        node_type = "tool"
        if any(llm in func_name.lower() for llm in ["llm", "chat", "completion", "invoke"]):
            node_type = "llm_call"

        # Create node
        node_id = f"node_{self.node_counter}"
        self.node_counter += 1

        node = WorkflowNode(
            id=node_id,
            node_type=node_type,
            name=func_name,
            location=f"{self.current_file}:{call.lineno}",
        )
        workflow.nodes[node_id] = node

        # Track tools
        if node_type == "tool":
            workflow.tools.append(func_name)

        return node_id

    def _process_if(self, if_stmt: ast.If, workflow: WorkflowGraph) -> Optional[str]:
        """Process if statement and add decision node"""
        node_id = f"decision_{self.node_counter}"
        self.node_counter += 1

        condition = ast.unparse(if_stmt.test) if hasattr(ast, 'unparse') else "condition"

        decision_node = WorkflowNode(
            id=node_id,
            node_type="decision",
            name=f"If: {condition[:30]}",
            location=f"{self.current_file}:{if_stmt.lineno}",
        )
        workflow.nodes[node_id] = decision_node

        # Process branches
        true_branch = None
        for stmt in if_stmt.body:
            branch_node = self._process_statement(stmt, workflow)
            if branch_node and not true_branch:
                true_branch = branch_node
                workflow.edges.append(WorkflowEdge(
                    from_node=node_id,
                    to_node=branch_node,
                    condition="true",
                    edge_type="conditional",
                ))

        false_branch = None
        for stmt in if_stmt.orelse:
            branch_node = self._process_statement(stmt, workflow)
            if branch_node and not false_branch:
                false_branch = branch_node
                workflow.edges.append(WorkflowEdge(
                    from_node=node_id,
                    to_node=branch_node,
                    condition="false",
                    edge_type="conditional",
                ))

        return node_id

    def _process_loop(self, loop_stmt: ast.AST, workflow: WorkflowGraph) -> Optional[str]:
        """Process loop statement"""
        node_id = f"loop_{self.node_counter}"
        self.node_counter += 1

        loop_node = WorkflowNode(
            id=node_id,
            node_type="decision",
            name="Loop",
            location=f"{self.current_file}:{loop_stmt.lineno}",
        )
        workflow.nodes[node_id] = loop_node

        # Process loop body
        body = loop_stmt.body if hasattr(loop_stmt, 'body') else []
        for stmt in body:
            body_node = self._process_statement(stmt, workflow)
            if body_node:
                workflow.edges.append(WorkflowEdge(
                    from_node=node_id,
                    to_node=body_node,
                    edge_type="loop",
                ))
                # Loop back
                workflow.edges.append(WorkflowEdge(
                    from_node=body_node,
                    to_node=node_id,
                    edge_type="loop",
                ))
                break  # Only process first statement for simplicity

        return node_id

    def _infer_workflow_type(self, node: ast.FunctionDef) -> WorkflowType:
        """Infer workflow type from function structure"""
        # Check for specific patterns
        has_loop = any(isinstance(n, (ast.While, ast.For)) for n in ast.walk(node))
        has_if = any(isinstance(n, ast.If) for n in ast.walk(node))

        # Check for ReAct pattern (Reasoning + Acting in loop)
        if has_loop:
            # Look for tool calls + LLM calls in loop
            return WorkflowType.REACT

        if has_if:
            return WorkflowType.CONDITIONAL

        return WorkflowType.SEQUENTIAL

    def _extract_tool_definition(self, node: ast.FunctionDef) -> None:
        """Extract tool definition from function"""
        tool_name = node.name
        docstring = ast.get_docstring(node)

        # Extract parameters
        params = [arg.arg for arg in node.args.args]

        self.result.tool_definitions[tool_name] = {
            "name": tool_name,
            "description": docstring or "",
            "parameters": params,
            "location": f"{self.current_file}:{node.lineno}",
        }

    def _extract_state_machine(self, node: ast.ClassDef) -> Optional[Dict]:
        """Extract state machine from class"""
        states = []
        transitions = []

        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                # Look for state transition methods
                if "transition" in item.name.lower() or "next" in item.name.lower():
                    transitions.append({
                        "method": item.name,
                        "location": f"{self.current_file}:{item.lineno}",
                    })

        if transitions:
            return {
                "class_name": node.name,
                "states": states,
                "transitions": transitions,
                "location": f"{self.current_file}:{node.lineno}",
            }

        return None

    # ===== Helper Methods =====

    def _get_call_name(self, call: ast.Call) -> str:
        """Get full name of a function call"""
        if isinstance(call.func, ast.Name):
            return call.func.id
        elif isinstance(call.func, ast.Attribute):
            return self._get_attribute_name(call.func)
        return "unknown"

    def _get_attribute_name(self, attr: ast.Attribute) -> str:
        """Get full dotted name of an attribute"""
        if isinstance(attr.value, ast.Name):
            return f"{attr.value.id}.{attr.attr}"
        elif isinstance(attr.value, ast.Attribute):
            return f"{self._get_attribute_name(attr.value)}.{attr.attr}"
        return attr.attr
