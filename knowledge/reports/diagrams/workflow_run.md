# Workflow: run

```mermaid
graph TD
    start_run(["Start: run"])
    node_0[["self.environment.reset"]]
    loop_1{"Loop"}
    node_2[["asyncio.run"]]
    end_run(["End: run"])
    start_run --> node_0
    loop_1 -->> node_2
    node_2 -->> loop_1
    node_0 --> loop_1
    loop_1 --> end_run
```