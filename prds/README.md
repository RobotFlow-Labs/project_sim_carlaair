# SIM-CARLAAIR PRD Suite

This directory contains the execution-ready PRDs for building the ANIMA wrapper around CARLA-Air. The scope is the current repo only; Unreal/CARLA/AirSim remain upstream runtime dependencies.

## Build Order

1. [PRD-01-foundation.md](PRD-01-foundation.md)
2. [PRD-02-core-model.md](PRD-02-core-model.md)
3. [PRD-03-inference.md](PRD-03-inference.md)
4. [PRD-04-evaluation.md](PRD-04-evaluation.md)
5. [PRD-05-api-docker.md](PRD-05-api-docker.md)
6. [PRD-06-ros2.md](PRD-06-ros2.md)
7. [PRD-07-production.md](PRD-07-production.md)

## Planning Notes

- `PRD-02` is the heart of the module: it reproduces the paper’s runtime contracts and coordinate alignment.
- `PRD-03` reproduces Section 5’s five workflows.
- `PRD-04` translates the paper tables into executable validation.
- `PRD-05` to `PRD-07` make the simulator usable in ANIMA stacks.
