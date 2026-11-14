## Why

Model identity (which model the user picked) is conflated with API behavior (which protocol and endpoint serves it). GPT6.1 Sol/Terra support both Chat Completions and Responses but tool calling requires Responses; GPT6 Luna supports Chat function calling only with reasoning_effort none. Prior model-attribute routing (A1/T1) is superseded and not binding. A service/route layer separates request recipient (service) from wire behavior (protocol adapter) so route selection is automatic, deterministic, and capability-gated, with no silent mid-conversation switch.

## What Changes

- **ADDED** service / protocol-adapter / route vocabulary: a service is the request recipient (auth, billing, catalog: OpenAI, Bedrock, Vertex, OpenRouter); a protocol adapter is shared wire behavior (Chat Completions, Responses, Anthropic Messages, Google); a route is a service offering of a model via a protocol with route-specific capabilities, constraints, and defaults.
- **ADDED** automatic route selection: filter routes by mandatory capabilities (notably Application tools), then apply deterministic preferences. Ordinary users never choose a protocol; selection runs on normalized requirements and history compatibility BEFORE protocol nativization, and never interprets opaque provider envelopes or rewrites harness correlation IDs. The conversation holds a route preference/pin, each turn records the actual route used, and in-flight tool ownership is tracked separately; exact pin lifetime is evaluated in design.
- **ADDED** closed route-configuration schema (deny-unknown-fields): data states WHICH supported behavior applies (endpoint, region, static headers, capability flags, defaults, named implementation selection); code defines WHAT it means (credential lifecycle, signing, computed headers, envelope/event/error adaptation). No DSL, arbitrary imports, embedded expressions, or generic rewrite pipeline.
- **MODIFIED** provider model operations to receive the resolved route alongside the model: chat packaging, token counting, and invocation extraction share one resolver entry so the three call sites cannot diverge.
- **REMOVED** nothing in phase 1; prior A1 attribute routing is superseded but left inert until the route layer lands. No silent provider/protocol failover; replay across a route mismatch fails visibly by default. Any supported conversion is explicit and deterministic at an approved boundary and preserves tools. Whole-turn exclusion for intentional user hide remains a separate display policy, not a replay rule.

## Capabilities

### New Capabilities

- `service-routes`: service / protocol-adapter / route model, closed configuration schema, automatic capability-gated selection over normalized requirements, conversation route preference with per-turn recorded actual route and separate in-flight tool ownership, explicit replay conversion boundaries with fail-visible default, and failure surfacing.

### Modified Capabilities

- `provider-model-operations`: converser operations (message preparation, token counting, invocation prepare/extract/execute) resolve and honor the selected route; route capability is an AND-gate with model attributes and user intent, narrower routes stay legitimate when tools are not mandatory, and truly inconsistent claims or no eligible route fail visibly.

## Impact

- Affected code (design only, no implementation in this change): `sources/aiwb/providers/` (registries, clients, conversers, interfaces), `sources/aiwb/gui/` (control selectors become display of pinned route, shared packaging entry, conversation-JSON persistence and upgrade), `data/providers/` (service catalog inventory: non-Pro Responses models and new families; shutdown vs deprecated distinction).
- Dependencies: R2 normalized invocation contract (`define-invocation-data-contract`) is preserved unchanged; Responses work in `artifacts/providers/1` and `artifacts/invocables/8,12` is reused as the first consumer, not re-derived. `todos/providers/3` stays the linked deferred Responses anchor; no duplicate implementation task trees.
- Out of scope: implementing any new service or adapter (route layer initially covers existing OpenAI Chat Completions and Anthropic Messages paths; Responses routes are inventoried as nonselectable metadata until the separate Responses change lands); staging/foundation boundary moves for the Python retrofit comparison; broad type remediation; container changes.
- Operator-approved direction (2026-11-14): explicit validated route changes, offline-safe restore, no silent history loss or failover, phase-1 non-Pro inventory (Luna reasoning-effort-none is Chat-tools-only, not a Responses constraint), shared facts plus route-specific profiles with no duplicate catalog. Remaining technical: confirmation phrasing and control placement, record shape and badge string, per-turn actual placement, exact data-tree layout.
