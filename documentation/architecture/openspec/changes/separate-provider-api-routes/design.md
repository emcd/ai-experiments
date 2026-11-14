## Context

Provider model selection today conflates which model the user picked with which wire protocol serves it. GPT6.1 Sol/Terra are reachable via both Chat Completions and Responses, but tool calling requires Responses; GPT6 Luna supports Chat function calling only with reasoning_effort none. Prior model-attribute routing (A1/T1) is superseded. The R2 invocation contract (`define-invocation-data-contract`, merged) is shipped: harness-minted correlation IDs reused on re-execution, opaque invocation supplements interpreted only by the originating converser. Responses packaging (`artifacts/providers/1`, stress corrections `artifacts/invocables/11,12`, matrix `artifacts/invocables/8`) is draft-only: transcript turn records, cause-tagged eligibility, latest-wins selection, and turn anchors are requirements under review, not shipped behavior. Stakeholders: BE API (this proposal), Invocables (R2 owner, Q1–Q10), FE Web (GUI seams, Q1–Q7), Coordinator/operator (pre-review gate).

## Goals / Non-Goals

**Goals:**

- Define service (request recipient: auth, billing, catalog) vs protocol adapter (shared wire behavior) vs route (service offering of a model via a protocol with route-specific capabilities and defaults).
- Specify automatic, deterministic, capability-gated route selection over normalized requirements before adapter nativization.
- Specify persistence (conversation route preference, per-turn actual route, separate in-flight ownership) with no silent mid-conversation switch and fail-visible replay mismatch.
- Enforce the configuration norm: data states WHICH supported behavior applies; code defines WHAT it means.

**Non-Goals:**

- Implementing any service or adapter; Responses is the first consumer, not a mandate to build Bedrock/Vertex/OpenRouter now.
- Changing the R2 descriptor/correlation/supplement contract.
- Deciding the exact data-tree layout beyond constraints; no pre-decided duplicate openai-responses tree.
- Broad type remediation, container changes, or Python-retrofit staging moves (comparison only).

## Decisions

### D1. Vocabulary (service / adapter / route)

A service owns the request relationship (endpoint, auth, billing, catalog). A protocol adapter owns wire semantics (Chat Completions, Responses, Anthropic Messages, Google) and is shared across services. A route binds one model through one service via one adapter with route-specific capability flags, constraints, and defaults, identified by a route identifier that disambiguates configured regions, endpoints, accounts, and adaptation profiles: the service, model, and protocol triple alone is not assumed globally unique, and deterministic tie-breakers order otherwise equivalent candidates. Shared model facts are not duplicated per API. Alternative (per-API model copies) rejected: it forks catalog truth and drifts.

### D2. Selection input and ordering

Route resolution receives the model address, normalized capability requirements (mandatory Application-tool need, reasoning need, token/attribute constraints), and a history-compatibility summary (existing turns' protocols, in-flight tool ownership). It runs BEFORE protocol nativization, which depends on the chosen adapter. It never interprets opaque provider envelopes and never rewrites harness correlation IDs. Selection is filter-then-prefer: drop routes missing any mandatory capability, then apply deterministic preferences (documented order, first match wins). Alternative (nativize-then-pick) rejected as circular; alternative (adapter inspects envelopes) rejected as a contract leak.

### D3. Closed configuration schema

Route/service configuration is a closed schema with deny-unknown-fields validation, same posture as invocation descriptors. Data carries endpoint, region, static headers, capability flags, defaults, and selection of named implementations. Code carries credential lifecycle and signing, computed headers, envelope/event/error adaptation, final-request auth, and retry ordering. No DSL, arbitrary imports, embedded expressions, or generic rewrite pipelines. Narrow extension points are added only for demonstrated requirements. Credentials are runtime-only and redacted. Cache intent (what is cached and why) is specified separately from service mechanism (how a service fetches).

### D4. Persistence: three distinct items

Conversation JSON owns a route preference record `{service, model, protocol, route_id, binding_revision}` (structured, not opaque). `binding_revision` is a nonsecret digest over the bound nonsecret fields (endpoint, region, auth-principal name, adaptation profile name, strategy names) computed at resolve time; no secret header or token value is ever persisted. Each committed turn records the actual route used. In-flight tool ownership (outstanding correlation IDs and their opaque supplements) belongs to the originating route and is never translated across routes. Default: the conversation preference is pinned once set and never changes automatically — no automatic change or failover. An explicit route-change action with compatibility checks is specified (not a permanent selector hard-lock, and fork is not required for every change): compatible changes apply with visible confirmation, while unsupported history conversion or unresolved in-flight tools propose fork or a new conversation. On restore, only local persisted and configuration evidence is compared — never credential acquisition, network access, or anything that blocks opening; a missing or drifted binding restores as unresolved. On send, credential validation runs and blocks or confirms as specified: same-ID config drift, renamed or removed routes, and unavailable credentials each fail visibly (re-resolution only with visible confirmation, never silent retarget), and request caches keyed to the old binding are invalidated. Remaining technical: exact confirmation phrasing and control placement.

### D5. No silent switch; shared resolver entry

After the first committed turn, chat packaging, token counting, and invocation extraction all read the effective route through one `resolve_route` + `package_provider_context` entry that accepts the operation context. Fresh requests resolve from normalized requirements against the conversation preference; extraction and execution of an existing response use the recorded originating route and in-flight owner from that operation context, never a re-resolution of the current preference from the selected model alone. Token counting takes the same context object as converse so counts equal sends. GUI selectors render the pinned route as display; the route-change gate lives in the selector event path as an explicit change action with compatibility checks (fork or a new conversation proposed only for unsupported conversion or unresolved in-flight tools).

### D6. Display, not selector

No protocol dropdown. The route descriptor exposes a closed display-only string (service, model, protocol) for a read-only conversation badge and optional per-turn metadata. Pre-route conversations render the legacy provider/model string with no route badge until upgraded.

### D7. Capability conjunction with separated Application and Provider tracks

Application tools and provider-native tools travel on separate capability tracks that must not be conflated. The `provider_native_tools_policy` seam (tri-state include/exclude/inherit, global default exclude in `auxdata.configuration`, per-conversation override on the conversation layout; `gui/updaters.py:803-813`) controls **provider-native presentation only**: whether Provider-processor invokers surface as visible-but-disabled rows. It never disables Application tool routes.

- **Application track:** route offers function calling AND model `supports_invocations` AND user selection (multichoice plus toggles plus cause-tagged eligibility, user exclude always wins). A model offering tools on one protocol route but not another (Sol Chat vs Responses) is a legitimate route distinction, not inconsistent metadata: the selector filters routes against the normalized mandatory requirements, keeping the narrower route only when tools are not required.
- **Provider-native track:** the policy seam gates surfacing of Provider-processor tools exclusively. Default exclusion of provider-native tools leaves selected Application tools resolving and executing normally on a capable route.
- Fail-visible behavior is reserved for truly inconsistent scoped claims (the same scope asserting both yes and no) or for no eligible route; silent downgrade is forbidden.

### D8. Upgrade and tolerant restore

Pre-route conversations carry no route record. Opening a legacy or unknown-route conversation works fully OFFLINE: no discovery, no credentials, no auto-routing. The recorded provider/client/model/protocol evidence is preserved as-is and the conversation is labeled unresolved where the route cannot be determined. On first send, the effective route is resolved and validated, with visible confirmation when it differs from the recorded evidence; token and preflight paths never silently guess another route. Route state lives outside per-canister attributes to avoid collision with Responses draft attributes.

### D9. Failure surfacing

Routing, auth, and transport failures use a consistent fail-visible status. They are not classified as extraction failures and do not reuse extraction-failure machinery. No silent provider/protocol failover. Retry ordering and final-request auth are defined in code, not configuration.

### D10. R2 preservation and route-boundary replay invariants

The R2 contract is untouched. The route boundary itself guarantees these replay invariants inline (normative in the `service-routes` spec, so no implementer depends on notebook snapshots): replay is ordered and complete per the originating adapter; no tool call crosses the boundary without its selected result; a mismatch between recorded history and the effective route fails visibly by default; supported conversions are explicit and deterministic at an approved boundary and preserve tools; intentional user-hide exclusion stays a separate display policy. Retained legacy behavior is delimited: pre-R2 metadata elision for pre-contract invocation history stays as-is, while route-boundary replay never silently elides for a route mismatch. Responses-specific packaging mechanics that realize these invariants on the Responses adapter (transcript turn records, turn anchors, cause-tagged eligibility, latest-wins selection, per-surface source of truth — drafted in `artifacts/providers/1` C1′–C9′) are explicitly deferred to the later formal Responses change anchored at `todos/providers/3`; this change owns only the boundary invariants, not the adapter internals. Any contradiction between a future route conversion and those invariants must be flagged explicitly, never silently redefined.

### D11. Catalog inventory scope

Phase-1 inventory covers non-Pro GPT6.1 Sol/Terra, GPT6 Luna, and GPT6 Astra where accessible, plus other documented active general families without claiming access from docs. Luna's `reasoning_effort=none` limitation applies to Chat Completions tools only and does not constrain its Responses route. Sol/Terra text may travel via Chat Completions while their tool calling requires Responses. Documented-shutdown models are distinguished from deprecated-but-live ones (removable vs retained with flags). Recommended layout: shared service/model facts plus route-specific capabilities and control profiles; no duplicate openai-responses catalog. Exact file layout remains a design detail settled during implementation planning.

### D12. Adaptation architecture and request lifecycle

Scope is deliberately narrow: the route layer initially covers the already-implemented operations paths — OpenAI Chat Completions and Anthropic Messages — so existing conversers keep working under resolved routes with no behavior change. Responses route metadata is inventoried (D11) but stays nonselectable until the registered `responses` adapter and its required capability and replay implementation (separate Responses change, `todos/providers/3`) exist; catalog metadata alone never yields a usable Responses tool route. No Bedrock, Vertex, or router service is implemented here, and no generic hook framework is invented. Adaptation points are a fixed enumeration — authentication, endpoint resolution, static headers, envelope encode, envelope decode, error mapping — and each names a registered code strategy; unknown strategy names are rejected at configuration validation.

- **Responsibilities.** The service and route registry (extended from `providers/registries.py`) owns service records, route records, and the closed configuration schema. Catalog acquisition and caching stays in `providers/utilities.py`, scoped by service, region, and account. Protocol adapters own shared wire semantics (envelope shapes, event and stream decoding, error taxonomy) and live in a proposed shared package `providers/protocols/` (one module per adapter: chat completions, responses, anthropic messages, google), which does not exist yet and is created by the implementation. Route propagation contract: client-owned converser operations (`providers/interfaces.py` `ConverserOperations`: `nativize_controls`, `nativize_messages_v0`, `execute_invocation`, `converse_v0`, token counting, serialization) receive an immutable operation context carrying the effective route — plus the recorded originating route and in-flight owner for extraction and execution — so the origin rule in D5 holds by construction; service modules never reinterpret canonical protocol semantics (the typed service envelope wrappers in the lifecycle above remain the approved adaptation mechanism).
- **Lifecycle.** Normalized input (messages, special data, capability requirements) enters the resolver, which filters routes on mandatory capabilities and applies deterministic preferences. The chosen protocol adapter performs canonical protocol encoding; the service envelope wrapper then applies service-specific wrapping and event normalization within its typed boundary (adapter output in, service request out — never a generic rewrite of arbitrary payloads); service adaptation resolves the endpoint and static headers; final auth applies credentials and signing; transport sends with the defined retry behavior. Decoding reverses the order: service envelope unwrap, then canonical protocol decode, then the shared error taxonomy. Normative retry and auth order: every retry re-applies fresh authentication and signing AFTER final endpoint, body, and header adaptation; streaming or ambiguous partial failures never blindly replay requests or tools and never silently switch route mid-attempt. Routing, auth, and transport failures surface with the consistent fail-visible status from D9.
- **Header and credential rules.** Auth-owned header names (authorization and provider signing headers) take precedence over static configured headers; protected-header checks and redaction are case-insensitive. Static configuration cannot define an auth-owned name and is rejected if it tries. Credential values are runtime-only and redacted in logs, errors, and persisted records; configuration carries only principal names such as `OPENAI_API_KEY`. Unsupported cache-intent values are rejected at validation and fail visibly instead of degrading silently.
- **Minimal declarative example** (illustrative; exact file layout stays a design detail):

```toml
[service.openai-direct]
auth_strategy = "env-bearer"
catalog_strategy = "openai-models-api"
credential_principal = "OPENAI_API_KEY"

[[service.openai-direct.routes]]
route_id = "gpt-6.1-sol-responses"
model = "gpt-6.1-sol"
protocol_adapter = "responses"
function_calling = true
```

`env-bearer`, `openai-models-api`, and `responses` are registered code strategy names, not expressions: the data selects them and the code defines them. The `responses` adapter name above is illustrative of the configuration shape; Responses routes stay nonselectable until the adapter is registered and its replay implementation lands.

## Risks / Trade-offs

- [Risk] Whole-turn behavior feels coarse when one tool result is hidden → Mitigation: intentional user hide stays a separate, explicit display policy; replay mismatch itself never hides silently.
- [Risk] Fail-visible replay blocks a conversation after an unsupported switch → Mitigation: explicit route-change action proposes fork or a new conversation only for unsupported conversion or unresolved in-flight tools; compatible changes proceed with visible confirmation.
- [Risk] Pinning the route default surprises users used to mid-chat model swaps → Mitigation: read-only badge plus explicit change action with compatibility checks; no silent drift in packaging or token counts; exact UX policy under operator review (O1).
- [Risk] Two routes serving one model tempt cache aliasing → Mitigation: catalog caches stay scoped by service, region, and account while request cache keys include the route; route is orthogonal to ModelAddress identity.
- [Risk] Credential handling across services diverges → Mitigation: per-service named code behind the existing Client/Conversers interface; no configurable credential flow.

## Migration Plan

1. Land this proposal with `provider-model-operations` delta and `service-routes` spec; no code changes in this commit.
2. Inventory catalog data (non-Pro Responses models, shutdown vs deprecated) as data-only deltas.
3. Implement the resolver + persistence + gate behind the shared packaging entry, initially covering the existing OpenAI Chat Completions and Anthropic Messages paths; pre-route conversations open offline and resolve with visible confirmation on first send. These implementation tasks belong to this architecture change and run in later commits for this same change only after this proposal is approved. Responses-adapter packaging internals (transcript records, streaming snapshots, turn anchors) belong to the separate Responses change anchored at `todos/providers/3`; this change owns only the route layer and its boundary invariants, with no duplicate task ownership.
4. Rollback covers the rollout, not just the paper: before any runtime ships, rollback is proposal deletion. Once schema or runtime work lands, rollback means versioning the route binding (old bindings restore as labeled-unresolved, never silently retargeted), tolerant restore of unknown record versions, and cache invalidation on binding change — never silent downgrade.

## Operator decisions (approved 2026-11-14) and remaining technical questions

- **Decided:** explicit route-change action with compatibility checks; fork or a new conversation proposed only for unsupported conversion or unresolved in-flight tools. Remaining technical: exact confirmation phrasing and control placement in the selector event path.
- **Decided:** offline open of legacy and unknown-route conversations with preserved evidence and unresolved labeling, plus visible confirmation on first send when the effective route differs; token and preflight paths never guess silently. Remaining technical: exact record shape and badge string (O4).
- **Decided:** phase-1 inventory scope (non-Pro GPT6.1 Sol/Terra plus GPT6 Luna plus GPT6 Astra where accessible, plus other documented active general families) with Luna validated cheaply live and no Responses-side reasoning-effort-none constraint. Remaining technical: exact file layout (a design detail, not a pre-decided duplicate tree).
- O4 (operator/FE): confirm conversation-JSON route record shape and badge string contents.
- O5 (Invocables): confirm per-turn actual-route field placement alongside the Responses turn anchor structure without merging the two records.
