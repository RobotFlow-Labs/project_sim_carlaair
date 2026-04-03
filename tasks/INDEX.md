# SIM-CARLAAIR Task Index

## Build Order

| Task | PRD | Depends | Goal |
|---|---|---|---|
| `PRD-0101` | PRD-01 | None | Remove `RYUJIN` scaffold identity |
| `PRD-0102` | PRD-01 | `PRD-0101` | Add settings and path resolution |
| `PRD-0103` | PRD-01 | `PRD-0102` | Validate reference repo and binary roots |
| `PRD-0104` | PRD-01 | `PRD-0103` | Add smoke-test fixtures and runtime port map |
| `PRD-0201` | PRD-02 | `PRD-0104` | Create `JointWorldBridge` |
| `PRD-0202` | PRD-02 | `PRD-0201` | Implement coordinate equations |
| `PRD-0203` | PRD-02 | `PRD-0202` | Define sensor packet contracts |
| `PRD-0204` | PRD-02 | `PRD-0203` | Add asset and map registry |
| `PRD-0205` | PRD-02 | `PRD-0204` | Add shared-tick integration tests |
| `PRD-0301` | PRD-03 | `PRD-0205` | Build workflow launcher/CLI |
| `PRD-0302` | PRD-03 | `PRD-0301` | Implement W1 + W2 runners |
| `PRD-0303` | PRD-03 | `PRD-0302` | Implement W3 + W4 runners |
| `PRD-0304` | PRD-03 | `PRD-0303` | Implement W5 RL env and tests |
| `PRD-0401` | PRD-04 | `PRD-0304` | Benchmark harness |
| `PRD-0402` | PRD-04 | `PRD-0401` | Table 3/4/5 summaries |
| `PRD-0403` | PRD-04 | `PRD-0402` | API compatibility report |
| `PRD-0404` | PRD-04 | `PRD-0403` | ROS2 contract report and final evaluator |
| `PRD-0501` | PRD-05 | `PRD-0304` | FastAPI models and health endpoint |
| `PRD-0502` | PRD-05 | `PRD-0501` | Workflow and benchmark API routes |
| `PRD-0503` | PRD-05 | `PRD-0502` | Dockerfile and compose stack |
| `PRD-0504` | PRD-05 | `PRD-0503` | Mount/health integration tests |
| `PRD-0601` | PRD-06 | `PRD-0304` | Topic map and ROS2 config |
| `PRD-0602` | PRD-06 | `PRD-0601` | Bridge publisher implementation |
| `PRD-0603` | PRD-06 | `PRD-0602` | Launch file and validation utilities |
| `PRD-0604` | PRD-06 | `PRD-0603` | Topic-count regression tests |
| `PRD-0701` | PRD-07 | `PRD-0404` | Release manifest |
| `PRD-0702` | PRD-07 | `PRD-0701` | Limitation and degradation matrix |
| `PRD-0703` | PRD-07 | `PRD-0702` | Package bundle and upload spec |
| `PRD-0704` | PRD-07 | `PRD-0703` | Production validation report |

## Critical Path

`PRD-0101 -> PRD-0201 -> PRD-0301 -> PRD-0401 -> PRD-0704`
