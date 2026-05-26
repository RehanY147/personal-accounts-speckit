<!--
SYNC IMPACT REPORT
==================
Version change: [template] → 1.0.0
Type of bump: MINOR (first full population of all principles and sections)

Modified principles:
  [PRINCIPLE_1_NAME] → I. Code Quality
  [PRINCIPLE_2_NAME] → II. Code Readability
  [PRINCIPLE_3_NAME] → III. SOLID Principles (NON-NEGOTIABLE)
  [PRINCIPLE_4_NAME] → IV. User Experience Consistency
  [PRINCIPLE_5_NAME] → V. Testing Standards

Added sections:
  - Quality Gates (replaces [SECTION_2_NAME])
  - Development Workflow (replaces [SECTION_3_NAME])
  - Governance

Removed sections: none

Templates reviewed:
  ✅ .specify/templates/plan-template.md — Constitution Check gate aligns with all 5 principles
  ✅ .specify/templates/spec-template.md — User Scenarios & Testing section aligns with Principle V
  ✅ .specify/templates/tasks-template.md — Test phases and TDD enforcement align with Principles III, V
  ✅ No commands templates found (directory empty)

Deferred items: none
-->

# Spec Kit Constitution

## Core Principles

### I. Code Quality

Every unit of code MUST be production-ready at the point it is merged.

- Functions and methods MUST have a single, clear responsibility (see Principle III).
- Cyclomatic complexity per function MUST NOT exceed 10.
- Dead code, commented-out blocks, and debug artifacts MUST be removed before merge.
- Dependencies MUST be justified; unused imports and packages MUST be removed.
- All public APIs and interfaces MUST handle error states explicitly — silent failures are prohibited.
- Performance-sensitive paths MUST include a complexity annotation or benchmark reference.

**Rationale**: Low-quality code compounds. Each merged shortcut raises the cost of every future change.
Code that cannot be understood, tested, or safely modified is a liability, not an asset.

### II. Code Readability

Code is written once and read many times. Readability MUST be a first-class constraint, not an afterthought.

- Names MUST be descriptive and domain-accurate. Abbreviations are only permitted when universally
  understood in context (e.g., `id`, `url`, `dto`).
- Functions MUST be short enough to read without scrolling (target ≤ 30 lines body; hard limit: 60).
- Nesting depth MUST NOT exceed 3 levels. Early returns and guard clauses MUST be used to reduce nesting.
- Comments MUST explain *why*, never *what*. Any comment that restates the code MUST be removed.
- Magic numbers and strings MUST be replaced with named constants or configuration values.
- File and module structure MUST mirror the domain language of the problem, not the implementation framework.

**Rationale**: Readable code reduces review time, shortens onboarding, and surfaces bugs earlier.
Cognitive load is a finite resource; every unnecessary indirection or opaque name consumes it.

### III. SOLID Principles (NON-NEGOTIABLE)

All object-oriented and component design MUST adhere to the five SOLID principles.

- **Single Responsibility**: Every class, module, and component MUST have exactly one reason to change.
  Mixed concerns (e.g., data access + business logic + presentation in one class) are a blocking violation.
- **Open/Closed**: Existing, tested code MUST be extended via new types or composition — not modified.
  Modification of a stable component to add a new feature is a design smell requiring justification.
- **Liskov Substitution**: Subtypes MUST be fully substitutable for their base types without altering
  program correctness. Downcasting and type-checking in polymorphic contexts are prohibited without
  documented justification.
- **Interface Segregation**: Interfaces MUST be narrow and client-specific. No class MUST implement
  methods it does not use. Fat interfaces MUST be split.
- **Dependency Inversion**: High-level modules MUST depend on abstractions, not concretions.
  Concrete dependencies MUST be injected, not instantiated internally, unless construction is the
  explicit responsibility of the class (e.g., a Factory).

**Rationale**: SOLID principles are the primary mechanism for managing complexity at scale.
Violations produce tightly coupled systems that are expensive to test, extend, and reason about.

### IV. User Experience Consistency

All user-facing interactions MUST follow a unified design language across the entire product surface.

- Error messages MUST be human-readable, actionable, and consistent in tone and format.
- Input validation feedback MUST appear at the earliest possible point (inline, not on submit where feasible).
- Navigation patterns, component layouts, and interaction flows MUST be consistent across equivalent
  screens and contexts. Deviations MUST be documented as intentional design decisions.
- Loading, empty, and error states MUST be explicitly designed and implemented — no undefined states.
- Accessibility (WCAG 2.1 AA minimum) MUST be verified for all new UI components.
- Terminology MUST be consistent: the same concept MUST use the same label everywhere in the UI.

**Rationale**: Inconsistent UX erodes user trust and increases support burden. Users build mental
models from patterns; every inconsistency is a tax on that model.

### V. Testing Standards

Tests are first-class code and MUST be treated with the same quality standards as production code.

- New features MUST be accompanied by tests. PRs without tests require explicit justification accepted
  by the reviewer.
- Tests MUST be written before implementation (TDD) for all business logic and service-layer components.
  The red-green-refactor cycle MUST be followed.
- Unit tests MUST be fast (< 100ms each), isolated, and deterministic. External I/O MUST be mocked or
  stubbed at the unit level.
- Integration tests MUST cover critical user journeys end-to-end without mocking the system under test.
- Contract tests MUST be written for all inter-service and API boundaries before those boundaries change.
- Test names MUST read as specifications: `given_[context]_when_[action]_then_[outcome]` or equivalent.
- Flaky tests MUST be fixed or removed immediately — a flaky test provides no signal and decays trust
  in the entire suite.
- Code coverage is a floor, not a target. 80% line coverage is the minimum; coverage gaming
  (testing trivial paths to hit the number) is a violation of this principle.

**Rationale**: Tests are the primary tool for verifying correctness, enabling refactoring, and
communicating intent. A codebase without trustworthy tests cannot be safely maintained or evolved.

## Quality Gates

The following gates MUST pass before any feature branch may be merged to the main branch.

- **Constitution Check** (plan.md gate): Implementation plan MUST explicitly verify compliance with
  all five principles before Phase 0 research begins and again after Phase 1 design.
- **No principle violations**: Cyclomatic complexity, nesting depth, dead code, and SOLID violations
  flagged by static analysis MUST be resolved, not suppressed.
- **Test gate**: All tests (unit, integration, contract) MUST pass. Coverage MUST meet or exceed the
  80% floor. No new skipped or disabled tests without documented expiry condition.
- **UX gate**: All user-facing states (loading, error, empty, success) MUST be implemented and
  reviewed before merge.
- **Readability gate**: Code review MUST include at least one readability-focused pass verifying
  naming, nesting depth, and comment hygiene.

Violations that cannot be resolved immediately MUST be logged in the plan.md Complexity Tracking
table with justification and a remediation ticket reference.

## Development Workflow

1. **Specify first**: No implementation begins without an approved spec.md capturing user stories
   with acceptance scenarios and independently testable slices.
2. **Plan second**: plan.md MUST include a Constitution Check section verifying all five principles.
3. **Test before code**: For each task, tests MUST be written and confirmed failing before the
   implementation is written.
4. **Review against constitution**: Every PR reviewer MUST verify the Constitution Check was completed
   and that no principle is violated in the diff.
5. **Incremental delivery**: Each user story MUST be independently deployable and demonstrable.
   Big-bang releases are an anti-pattern under this constitution.
6. **Refactor continuously**: Technical debt accumulated during a sprint MUST be addressed within
   the same sprint. Debt items deferred beyond one sprint MUST be tracked as explicit tasks.

## Governance

This constitution supersedes all other informal practices. When conflict arises between convenience
and a principle, the principle wins unless a formal exception is filed.

**Amendment procedure**:
1. Propose the amendment as a PR modifying this file with a rationale section.
2. Amendment requires approval from at least one principal maintainer.
3. MAJOR amendments (principle removal or redefinition) require team-wide review and a migration
   plan for existing code.
4. All amendments MUST update `LAST_AMENDED_DATE` and increment `CONSTITUTION_VERSION` per semantic
   versioning rules defined in the governance preamble.

**Compliance review**: All PRs MUST reference this constitution in their review checklist.
The Constitution Check gate in plan.md is the primary enforcement mechanism.

**Versioning policy**:
- MAJOR: Principle removal or backward-incompatible redefinition.
- MINOR: New principle, new section, or materially expanded guidance.
- PATCH: Clarifications, wording fixes, non-semantic refinements.

**Version**: 1.0.0 | **Ratified**: 2026-05-26 | **Last Amended**: 2026-05-26
