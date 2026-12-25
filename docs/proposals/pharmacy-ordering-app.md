# Proposal: Pharmacy ordering app (issue #14)

Refs [#14](https://github.com/joeflack4/personal-projects/issues/14). Status: proposal only, nothing built. All data would be synthetic.

## Problem

Clinics that send orders to pharmacies (or buy stock from them) juggle four things in separate places: the prescription or order itself, whether the patient's plan allows it (quantity and refill limits, prior authorization), the money (what was billed, what the plan paid, what the patient owes), and reconciliation (did what was ordered match what was filled and paid). The idea is one TypeScript app that follows an order from draft to paid.

## What exists today

- **E-prescribing networks:** Surescripts carries NCPDP SCRIPT transactions (NewRx, RxChange, RxRenewal, CancelRx, RxFill) between prescribers and pharmacies. Most EHRs already do this.
- **Pharmacy and 340B tools:** Omnicell 340B, ScriptPro, Wellpartner 340B Counter and McKesson tools cover ordering, inventory separation and claims reconciliation, mostly from the pharmacy or hospital side.
- **Public programs:** e.g. Texas's state portal where clinics order 340B drugs and must reconcile inventory before reordering.
- **Gap (to verify):** small clinics seem to get a thin layer on top of the EHR. The niche is a clinic-side view that ties order, plan limits and reconciliation together. I did not find a clear clinic-focused product, so competitor research needs a second pass.

## Key workflows

1. Create an order or prescription for a patient (drug, quantity, days' supply, refills, pharmacy).
2. Check plan rules before sending: quantity limit, refill-too-soon, formulary tier, prior authorization needed.
3. Send to the pharmacy and track status (received, filled, change requested, denied, cancelled).
4. Handle pharmacy change requests (substitution, clarification) with a staff approval step.
5. Billing: expected price and patient copay versus the pharmacy's or plan's claim result.
6. Reconciliation: match orders, fills and payments; flag mismatches (short fill, wrong price, never filled, paid twice) into a work queue.

## Standards and compliance

- **NCPDP SCRIPT** for prescription messages. CMS requires version 2023011 after a transition, and 2017071 is retired for HHS use from January 1, 2028. A real build would target 2023011. Production access goes through a network such as Surescripts and needs certification, so it is out of scope for an MVP.
- **NCPDP Telecommunication standard** for pharmacy claims (the real-time billing format). Also out of scope for the MVP; model the same fields in plain JSON.
- **HIPAA:** any real PHI makes the clinic a covered entity and us a business associate. Needs a BAA with every vendor and host, audit logging, encryption, access control and breach procedures. Controlled substances add EPCS rules (two-factor signing, DEA requirements). The demo avoids all of this by using synthetic data only, and should say so on screen.
- **FHIR R4** (`MedicationRequest`, `Claim`, `ClaimResponse`, `Coverage`) is a reasonable internal model and matches the CarePath work (see `docs/carepath.md`).

## Suggested MVP (mock data only)

- Seeded synthetic clinic, patients, plans, drug list and two fake pharmacies.
- Order form with live plan-rule checks and clear reasons for blocks.
- A simulated pharmacy that returns fill, partial fill, change request or denial after a delay.
- Billing view: expected versus returned amounts.
- Reconciliation queue with mismatch types, resolve or dispute actions, and an audit trail.
- A small dashboard: open orders, blocked orders, unreconciled dollars.
- Out of the MVP: real NCPDP or Surescripts connections, real payments, controlled substances, auth beyond demo sign-in.

## Suggested stack

TypeScript throughout: Next.js or React plus a Node API (Fastify or NestJS), Postgres with Prisma or Drizzle, Zod for message schemas, Vitest and Playwright. Deploy to Cloud Run like the other demos. Keep plan rules as pure functions with a table of test cases, since that is the core logic and easy to test.

## Risks

- Real e-prescribing and claims need paid network access and certification, so the MVP can only be a simulation.
- Plan and billing rules vary a lot; a toy ruleset may look unrealistic to domain experts.
- Compliance scope creeps the moment real data appears.
- Crowded space with large incumbents; value is the demo and clinic-side focus, not a product launch.

## Open questions for Joe

1. Goal: portfolio demo only, or a path to real clinic use?
2. Which side is the user: clinic staff ordering prescriptions, or a clinic buying stock (340B-style)?
3. Should it share the CarePath FHIR server and patients, or stand alone?
4. How deep on reconciliation versus ordering for the first cut?
5. Is an AI helper wanted (explain denials, draft appeal text), as in CarePath, or keep it rules-only?

## Sources

[NCPDP SCRIPT overview](https://Www.Wikipedia.org/wiki/NCPDP_SCRIPT), [CMS e-prescribing standards](https://www.cms.gov/medicare/e-health/eprescribing/eprescribing-standards-and-requirements), [Surescripts e-prescribing](https://surescripts.com/what-we-do/e-prescribing), [Omnicell 340B](https://www.omnicell.com/340b), [Texas DSHS ordering and inventory policy](https://www.dshs.texas.gov/sites/default/files/pharmacy/340B/policies/2023-008%20Covered%20Entity%20Ordering%20and%20Inventory%20Tracking.pdf), [Wellpartner 340B Counter](https://wellpartner.com/solutions/340b-counter).
