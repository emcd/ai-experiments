> Proposal-only change: this commit carries no implementation. The tasks below belong to this
> architecture change and run only after this proposal is approved, in later implementation
> commits for this same change (not a different change). Responses-adapter packaging internals
> (transcript records, streaming snapshots, turn anchors) belong to the separate Responses change
> anchored at `todos/providers/3`, not here.

## 1. Closed Route Configuration

- [ ] 1.1 Define route and service configuration schema with deny-unknown-fields validation.
- [ ] 1.2 Name the supported behavior set per route (capability flags, defaults, named implementation selection) with data-only records.
- [ ] 1.3 Keep credential lifecycle, signing, computed headers, envelope and error adaptation, final-request auth, and retry ordering in code with no configurable flow.

## 2. Route Resolution

- [ ] 2.1 Implement filter-then-prefer selection over normalized requirements and history compatibility before adapter nativization.
- [ ] 2.2 Enforce mandatory Application-tool gating with legitimate narrow-route distinction preserved and fail-visible reporting reserved for truly inconsistent claims or no eligible route, keeping user-exclude precedence.
- [ ] 2.3 Expose one shared resolve_route plus package_provider_context entry used by chat, token count, and extraction.

## 3. Persistence Gate And Display

- [ ] 3.1 Persist the structured route preference with a nonsecret binding revision in conversation JSON outside per-canister attributes; never persist secret headers or tokens.
- [ ] 3.2 Record the actual route per committed turn and track in-flight tool ownership separately.
- [ ] 3.3 Implement the explicit route-change action with compatibility checks, proposing fork or a new conversation only for unsupported conversion or unresolved in-flight tools.
- [ ] 3.4 Render the pinned route as a read-only badge with no protocol selector; render pre-route history from recorded evidence with an unresolved label.
- [ ] 3.5 Open legacy and unknown-route conversations offline with preserved evidence; require visible confirmation on first send when the effective route differs and never guess silently in token or preflight paths.

## 4. Provider Integration

- [ ] 4.1 Thread the resolved route through converser message preparation, token counting, invocation prepare, extract, and execute paths.
- [ ] 4.2 Keep the R2 descriptor, correlation identifier, and opaque supplement contract unchanged with no envelope interpretation or identifier rewrites in routing.
- [ ] 4.3 Surface routing, authentication, and transport failures with a consistent fail-visible status distinct from extraction failures.

## 5. Catalog Inventory

- [ ] 5.1 Inventory non-Pro GPT6.1 Sol and Terra, GPT6 Luna, and GPT6 Astra where accessible, keeping Luna reasoning-effort-none scoped to Chat Completions tools and Sol and Terra tool calling on Responses.
- [ ] 5.2 Include other documented active general families without access claims and mark documented-shutdown models separately from deprecated-but-live ones.
- [ ] 5.3 Use shared service and model facts with route-specific capabilities and control profiles and no duplicate catalog.

## 6. Validation

- [ ] 6.1 Validate the change with openspec validate separate-provider-api-routes --strict and openspec validate --all --strict.
- [ ] 6.2 Add offline-fixture runtime tests for deterministic selection and ties, capability filtering with user policy, and the shared chat and token context producing identical sends and counts.
- [ ] 6.3 Add runtime tests for origin extraction and re-execution after preference changes, route drift with binding revision mismatch, and offline legacy and unknown-route restore with unresolved labeling.
- [ ] 6.4 Add runtime tests for fork and truncate carrying per-turn actuals, no silent failover, and auth and cache adaptation against offline fixtures.
- [ ] 6.5 Add OpenAI and Anthropic compatibility checks against recorded fixtures, plus packaging, data, and entrypoint checks.
- [ ] 6.6 Gate implementation review on pytest, Ruff, Pyright, packaging, data, and entrypoint checks green; mark live service tests account-gated and excluded from default runs.
