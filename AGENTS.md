# Agent Instructions

## Objective

Optimise token consumption per correctly completed task. Preserve correctness, security, reproducibility and maintainability.

## Scope and context

- Limit work to the requested task and directly affected components.
- Use targeted searches and relevant file sections rather than broad repository scans.
- Read additional files only when needed to understand dependencies, interfaces or behaviour.
- Avoid loading large datasets, generated files, notebook outputs, build artefacts and dependency directories unless directly relevant.
- Reuse previously established context unless there is evidence that it has changed.
- Use existing project documentation rather than reconstructing documented architecture.

## Implementation

- Prefer the smallest coherent change that satisfies the acceptance criteria.
- Reuse existing functions, utilities, dependencies and design patterns.
- Avoid unrelated refactoring, formatting changes and dependency updates.
- Preserve public interfaces and backward compatibility unless explicitly requested otherwise.
- Do not modify generated artefacts when their source or generator should be modified instead.

## Execution and validation

- Reuse the existing development environment and dependency configuration.
- Begin with targeted tests for affected functionality.
- Expand validation when changes affect shared interfaces, dependencies, security or data integrity.
- Run all checks required by the repository before declaring the task complete.
- Use concise command output and inspect relevant failure messages rather than complete logs.
- Do not repeat unsuccessful commands without changing the approach.
- After repeated unsuccessful attempts, reassess the underlying cause before proceeding.
- Report unavailable checks and environmental limitations explicitly.

## External resources

- Prefer local fixtures and mocks for routine testing.
- Avoid unnecessary external API calls, dataset downloads and full documentation builds.
- Use network-dependent integration tests when required by the task.
- Never expose credentials, tokens or other secrets.

## Completion

- For straightforward tasks, proceed directly without an elaborate written plan.
- For complex tasks, use a short plan with verifiable milestones.
- Complete the requested implementation and appropriate validation before stopping.
- Do not expand the task into unrelated improvements.
- Report the changes, validation results and remaining issues concisely.
- Do not reproduce entire files or diffs in the final response unless requested.
