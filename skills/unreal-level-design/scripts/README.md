# Deterministic helpers

V0.1 ships a single engine-independent helper. It reads JSON and writes a report; it cannot modify a UE map.

~~~bash
python compare_snapshots.py before.json after.json --output report.json
~~~

Use Python 3.10+ and a fresh output path; an existing report or source file is never overwritten.

Input accepts either:
- a list of actor records, as exported by the original workflow;
- an object containing "actors" and optional "world" fields.

Each actor must provide unique `id`, `path`/ `name`, or (if none are present for both inputs) `label`. A stable ID is preferred. Choose the same identity field for both snapshots, e.g., `--identity label` only if labels are unique. Different world identifiers are rejected unless one is absent; do not compare different levels as if they were the same.

Optional `loc`, `rot`, `scale` are finite arrays of three numbers. Rotations are [roll, pitch, yaw] in degrees. Missing properties are logged as uncomparable. The script compares orientation via normalized quaternion similarity, tolerating Euler representation differences; default tolerances are 0.01 UE units, 0.01 degrees, and 0.001 scale units. Asset/class/folder are compared if present in both. It reports new, missing, moved, scaled, rotated actors and metadata changes. A changed count is not a defect verdict: compare it to the approved plan.

**Limitations:** identity must be stable across snapshots; if a rename is intentionally part of the task and only labels change, use actor IDs. UE rotation semantics are based on the explicit axis convention; if data contains quaternions or another convention, normalize it before comparing. The helper does not validate collision, physical geometry, actual material equality, lights or gameplay.

Future helpers should remain read-only by default and use a separate explicit mutation interface when truly needed. Add a script only after a concrete repeated use case, a verified engine compatibility matrix and tests; avoid an additional MCP server. Add portable snapshot exporting, parameter catalogs or screenshot/trace helpers when they have real editor validation.
