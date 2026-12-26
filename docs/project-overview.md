# Orpheus: project overview

## Purpose

Orpheus helps security engineers decide what to test in a specific application. It builds an explicit model of the application's features, APIs, workflows, business logic, trust boundaries, and security controls. It then uses that model to identify relevant vulnerability classes and, in later milestones, retrieve supporting security research and generate actionable test cases.

## Product principle

> Know the application. Find what to break.

## Problem

Generic security checklists are often insufficiently contextual. They can miss application-specific risks and spend time on tests that do not apply. Security research is also spread across reports, payload collections, bypass techniques, CVEs, and testing playbooks.

Orpheus connects application context to relevant security research and practical tests.

## Intended users

- Application security engineers
- Product security engineers
- Penetration testers conducting authorised assessments
- Security researchers assessing application-specific attack surfaces

## Initial user journey

1. Create a project.
2. Describe the application, import documentation/API specifications, or do both.
3. Review the extracted application context.
4. Answer clarifying questions.
5. Approve the application context.
6. Review and approve a justified vulnerability scope.
7. In a later milestone, retrieve relevant HexBrain intelligence.
8. In a later milestone, generate and review test cases.

## First milestone: working vertical slice

Deliver a runnable CLI workflow that:
- Creates an assessment project.
- Accepts an application description.
- Asks clarifying questions when material information is missing.
- Produces a validated application_context.json.
- Allows the user to review and approve the context.
- Produces a justified vulnerability scope.
- Allows the user to review and approve the scope.

No HexBrain calls are made in this milestone. Prove the core workflow before adding external integrations.

## Non-goals for the initial release

- Autonomous vulnerability scanning or exploitation.
- Sending requests to assessment targets.
- Automatic remediation or code changes.
- A web frontend.
- A vector database or bulk mirroring of HexBrain.
- Multi-user hosted deployment.

## Product principles

- Start small and keep the first implementation runnable.
- Distinguish user-provided facts, document-extracted facts, model inferences, and unknowns.
- Require approval before moving past important workflow gates.
- Keep LLM providers and intelligence sources behind replaceable interfaces.
- Preserve source references and explain why a vulnerability class is relevant.
- Treat uploaded documents and retrieved research as untrusted data.
