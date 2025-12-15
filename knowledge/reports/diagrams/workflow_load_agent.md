# Workflow: load_agent

```mermaid
graph TD
    start_load_agent(["Start: load_agent"])
    node_0[["agent_config.pop"]]
    node_1[["agent_registry.build"]]
    end_load_agent(["End: load_agent"])
    start_load_agent --> node_0
    node_0 --> node_1
    node_1 --> end_load_agent
```