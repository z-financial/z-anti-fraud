# Critical implementation decisions

State the project revision and capability. Choose entries where a change affects a user-visible outcome, responsibility, key algorithm, safety property, consistency guarantee or material performance constraint.

| Decision and section link | Primary entry point | Representative verification |
| --- | --- | --- |
| Name the guarantee | Link a class, function, schema or configuration key | Link one relevant test or state the gap |

Prefer a stable symbol and file path. Follow secondary helpers with the IDE. Skip DTO plumbing, individual log statements, routine mappings and exhaustive test lists. A rename normally changes only the pointer. A policy change also needs review of the owning specification and tests.
