## ADDED Requirements

### Requirement: Service Adapter Route Vocabulary

The system SHALL distinguish service (request recipient owning auth, billing, and catalog), protocol adapter (shared wire behavior), and route (one service offering one model via one protocol with route-specific capabilities, constraints, and defaults).

#### Scenario: Route describes a service offering

- **WHEN** a model is reachable through a service over a protocol
- **THEN** a route record with a disambiguating route identifier binds the service, the model, and the protocol with that route's capability flags and defaults, coexisting with sibling routes that differ by configured region, endpoint, account, or adaptation profile

#### Scenario: Triple alone is not assumed unique

- **WHEN** two configured offerings share service, model, and protocol but differ by region, endpoint, account, or adaptation profile
- **THEN** each carries a distinct route identifier and deterministic tie-breakers order otherwise equivalent candidates

#### Scenario: Model facts stay shared across protocols

- **WHEN** one model is offered via two protocols
- **THEN** shared model facts are stored once and referenced by both routes without per-API duplication

### Requirement: Closed Route Configuration

The system SHALL validate route and service configuration against a closed schema that rejects unknown fields.

#### Scenario: Unknown configuration field is rejected

- **WHEN** route or service configuration contains a field outside the supported set
- **THEN** validation fails visibly instead of silently ignoring the field

#### Scenario: Configuration selects but does not define behavior

- **WHEN** configuration names an endpoint, region, static header set, capability flag, default, or named implementation
- **THEN** the named code implementation owns credential lifecycle, signing, computed headers, envelope and error adaptation, final-request auth, and retry ordering

### Requirement: Capability Gated Route Selection

The system SHALL resolve the route from normalized capability requirements and history compatibility before protocol-specific nativization, filtering out routes missing any mandatory capability and then applying deterministic preferences.

#### Scenario: Mandatory Application tools filter routes

- **WHEN** the request requires Application tools and a route does not offer function calling
- **THEN** that route is excluded from selection

#### Scenario: Default provider-native exclusion leaves Application tools unaffected

- **WHEN** the provider-native tools policy is at its default exclusion and the user has selected Application tools on a route that offers function calling
- **THEN** selection resolves the capable route and invocation preparation and execution proceed normally, because the policy seam governs provider-native presentation only and never disables Application tool routes

#### Scenario: Narrower route serves when tools are not required

- **WHEN** the request does not require Application tools and the model offers tools on one protocol route but not another
- **THEN** the narrower route remains eligible and the distinction is treated as legitimate routing information rather than inconsistent metadata

#### Scenario: Truly inconsistent claims fail visibly

- **WHEN** the same configuration scope asserts both presence and absence of a capability, or no route satisfies the mandatory requirements
- **THEN** selection fails visibly instead of silently downgrading

#### Scenario: Selection precedes nativization

- **WHEN** a request is prepared for a model with multiple routes
- **THEN** resolution completes using the model address, normalized requirements, and history compatibility before any adapter nativizes the payload

#### Scenario: Opaque envelopes and correlation IDs pass through untouched

- **WHEN** route resolution runs with in-flight tools present
- **THEN** it neither interprets opaque provider envelopes nor rewrites harness correlation IDs

### Requirement: Persisted Route Preference With Per Turn Actual

The system SHALL persist a structured route preference per conversation, record the actual route per committed turn, and track in-flight tool ownership separately from both.

#### Scenario: Preference persists across sessions

- **WHEN** a conversation with a resolved route is saved and reopened
- **THEN** the same structured route preference of service, model, protocol, route identifier, and binding revision is restored, and no secret header or token value is ever persisted

#### Scenario: Same identifier redefined to another binding fails visibly

- **WHEN** the stored route identifier now resolves to different nonsecret binding fields of endpoint, region, authentication principal, or adaptation profile
- **THEN** sending fails visibly instead of silently retargeting, re-resolution requires visible confirmation, and request caches keyed to the old binding are invalidated

#### Scenario: Renamed route restores as unresolved

- **WHEN** the stored route identifier no longer exists or credentials for its authentication principal are unavailable
- **THEN** the conversation still opens offline and read-only with its recorded evidence and an unresolved label, and sending fails visibly rather than guessing another route

#### Scenario: Turn records its actual route

- **WHEN** a turn commits under a route
- **THEN** the turn record carries that actual route independently of later preference changes

#### Scenario: In-flight tools stay owned by their route

- **WHEN** tools are outstanding under one route
- **THEN** their correlation identifiers and opaque supplements remain owned by that route and are never translated to another route

### Requirement: Explicit Route Change Without Silent Failover

The system SHALL pin the conversation route preference by default with no automatic change or failover, and SHALL require an explicit route-change action with compatibility checks.

#### Scenario: Compatible route change proceeds visibly

- **WHEN** the user requests a route change whose history converts at an approved boundary with no unresolved in-flight tools
- **THEN** the change applies with visible confirmation and the new preference is recorded

#### Scenario: Unsupported conversion proposes a fork

- **WHEN** the requested route cannot convert the existing history or in-flight tools remain unresolved
- **THEN** the system proposes a fork or a new conversation instead of converting lossily

#### Scenario: Shared resolver serves all call sites

- **WHEN** chat packaging, token counting, or invocation extraction needs the effective route
- **THEN** all three call sites use the same resolver entry and the token path counts exactly what the converser will send

#### Scenario: Existing response extracts via its origin after a preference change

- **WHEN** the conversation preference changes after a response was recorded under an earlier route
- **THEN** extraction and execution of that response keep using its recorded originating route and in-flight owner rather than re-resolving the new preference from the selected model alone

### Requirement: Display Only Route Identity

The system SHALL expose the route as a closed display-only string without offering a protocol selector to ordinary users.

#### Scenario: Active route is shown as a badge

- **WHEN** a conversation has a resolved route
- **THEN** the interface shows service, model, and protocol as read-only text

#### Scenario: Pre-route history renders without a route badge

- **WHEN** a conversation predates route records
- **THEN** it renders the recorded provider and model evidence with no route badge until upgraded

### Requirement: Offline Tolerant Restore With Visible Confirmation

The system SHALL open legacy or unknown-route conversations offline without discovery, credentials, or auto-routing, preserving recorded evidence and labeling the route unresolved where it cannot be determined.

#### Scenario: Legacy conversation opens offline

- **WHEN** a pre-route conversation is opened with no network, credentials, or catalog access
- **THEN** it opens showing its recorded provider, client, model, and protocol evidence with an unresolved route label

#### Scenario: First send confirms a differing route

- **WHEN** the first send resolves an effective route that differs from the recorded evidence
- **THEN** the system requires visible confirmation before proceeding and the token path never silently substitutes another route

### Requirement: Fail Visible Routing Failures Distinct From Extraction

The system SHALL surface routing, authentication, and transport failures with a consistent fail-visible status that is distinct from invocation extraction failures.

#### Scenario: Routing failure is reported distinctly

- **WHEN** route resolution, authentication, or transport fails
- **THEN** the failure is reported as a routing failure and is never classified as an extraction failure

#### Scenario: Replay mismatch fails visibly by default

- **WHEN** recorded history cannot replay under the effective route
- **THEN** replay fails visibly unless an explicit deterministic conversion at an approved boundary preserves tools, and intentional user-hide exclusion remains a separate display policy

### Requirement: Separated Catalog And Request Cache Scopes

The system SHALL scope catalog caches by service, region, and account while request cache keys include the route.

#### Scenario: Same model via two routes does not alias caches

- **WHEN** one model is reachable via two routes with different billing or behavior
- **THEN** a request cached under one route is never served as the other route's result

### Requirement: Adaptation Uses Registered Strategies Without Embedded Logic

The system SHALL implement route and service adaptation exclusively through a fixed enumeration of adaptation points naming registered code strategies, with no domain-specific language, arbitrary imports, embedded expressions, or generic rewrite pipelines.

#### Scenario: Unknown strategy name is rejected

- **WHEN** route or service configuration names a strategy outside the registered set for authentication, endpoint resolution, static headers, envelope encode, envelope decode, or error mapping
- **THEN** configuration validation rejects it instead of attempting dynamic loading

#### Scenario: Static headers cannot claim auth-owned names

- **WHEN** static header configuration includes an authorization or provider signing header name in any letter casing
- **THEN** validation rejects it, and at send time auth-owned headers take precedence over static configured headers

#### Scenario: Credentials stay runtime-only and redacted

- **WHEN** credentials are used for final-request authentication or signing
- **THEN** only principal names appear in configuration and persisted records, values are applied at send time, redaction of values and protected header names is case-insensitive, and values never appear in logs, errors, or stored state

#### Scenario: Retries re-apply fresh auth after final adaptation

- **WHEN** a send attempt fails and a retry is permitted
- **THEN** the retry re-applies fresh authentication and signing after final endpoint, body, and header adaptation rather than replaying a stale signed request

#### Scenario: No blind replay or mid-stream route switch

- **WHEN** a streaming or ambiguous partial failure occurs
- **THEN** the system never blindly replays requests or tools and never silently switches route mid-attempt; the failure surfaces visibly or resumes only through an explicit deterministic path that preserves tools

#### Scenario: Unsupported cache intent fails visibly

- **WHEN** configuration carries a cache-intent value outside the supported set
- **THEN** validation rejects it and the failure surfaces visibly instead of degrading to an assumed caching behavior

### Requirement: Route Boundary Preserves Replay Invariants

The system SHALL guarantee invocation replay invariants at the route boundary without depending on adapter-specific packaging internals.

#### Scenario: Ordered and complete replay per originating adapter

- **WHEN** recorded turns replay under their originating route
- **THEN** replay preserves the originating adapter order and completeness for those turns

#### Scenario: No tool call crosses the boundary without its result

- **WHEN** recorded history includes tool calls
- **THEN** no tool call is presented to the effective route without its selected result, and a mismatch fails visibly by default

#### Scenario: Supported conversions are explicit and tool-preserving

- **WHEN** history converts across routes at an approved boundary
- **THEN** the conversion is explicit and deterministic and preserves tools, and any conversion that cannot preserve tools is refused visibly instead of applied lossily

### Requirement: Phase One Catalog Inventory

The system SHALL inventory non-Pro GPT6.1 Sol and Terra, GPT6 Luna, and GPT6 Astra where accessible, plus other documented active general families without claiming access from documentation alone.

#### Scenario: Luna Responses route carries no reasoning effort constraint

- **WHEN** the GPT6 Luna Responses route is inventoried
- **THEN** it carries no reasoning-effort-none constraint, which applies to Chat Completions tools only

#### Scenario: Sol and Terra tool routes require Responses

- **WHEN** GPT6.1 Sol or Terra tool calling is inventoried
- **THEN** the tool-capable route is the Responses route even though plain text may travel via Chat Completions

#### Scenario: Shutdown models are distinguished from deprecated live models

- **WHEN** the catalog is refreshed
- **THEN** documented-shutdown models are marked removable while deprecated-but-live models are retained with flags

#### Scenario: Responses routes stay nonselectable until the adapter exists

- **WHEN** catalog metadata describes a Responses route whose adapter is not registered or whose replay implementation has not landed
- **THEN** the route is excluded from selection even when its capability flags would otherwise satisfy the requirements, so catalog metadata alone never yields a usable Responses tool route

#### Scenario: Registered adapter without replay support stays nonselectable

- **WHEN** the Responses adapter is registered but the required replay implementation for the route has not landed
- **THEN** the route is excluded from selection until all mandatory capability and replay support is present

#### Scenario: Replay metadata without a registered adapter stays nonselectable

- **WHEN** replay support is described for a Responses route whose adapter is not registered
- **THEN** the route is excluded from selection; a route is eligible only when its adapter is registered and all mandatory capability and replay support is present
