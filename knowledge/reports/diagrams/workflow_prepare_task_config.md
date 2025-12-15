# Workflow: prepare_task_config

```mermaid
graph TD
    start_prepare_task_config(["Start: prepare_task_config"])
    decision_0{"If: not str(taskwithyaml).endswith"}
    decision_1{"If: not os.path.exists(taskwithyam"}
    node_2[["yaml.safe_load"]]
    node_3[["output_parser_registry.build"]]
    loop_4{"Loop"}
    node_5[["load_memory"]]
    end_prepare_task_config(["End: prepare_task_config"])
    start_prepare_task_config --> decision_0
    decision_0 --> decision_1
    decision_1 --> node_2
    node_2 --> node_3
    loop_4 -->> node_5
    node_5 -->> loop_4
    node_3 --> loop_4
    loop_4 --> end_prepare_task_config
```