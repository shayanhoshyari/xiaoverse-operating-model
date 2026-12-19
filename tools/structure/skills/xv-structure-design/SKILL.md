---
name: xv-structure-design
description: Use on request to write or revise a DESIGN.md that specifies the contract of nearby code, and when changing or refactoring code that has a DESIGN.md.
---

# Design docs

Put `DESIGN.md` beside the code it describes. Only behavior stated in that file is a contract.
Write the guarantees a caller or maintainer relies on, such as interfaces, inputs and outputs,
state, invariants and failure behavior where any of those matter. State constraints on the
implementation when the project depends on them.

Keep the contract current as behavior changes. Put install instructions in setup docs, usage
guidance in the skill or README, and alternatives, rollout steps and decisions for a single
change in its plan. Describe implementation details in code unless callers depend on them.

## Changing code

Behavior the `DESIGN.md` does not state, such as the response to an invalid request, may change
in a refactor, for example to a new framework's defaults. Update the tests and say what changed;
don't preserve it. Behavior it states holds unless the contract is revised too.
