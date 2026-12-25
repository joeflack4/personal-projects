# Proposal: point-of-care overlay for CarePath

Status: proposal only, nothing built. Refs issue #13.

## Idea

A browser extension that watches a health-record (EHR) web page, works out which patient is open, and shows a small panel of "what needs attention" for that patient: missing or late lab results, unreviewed abnormal results, open items in the staff queue, and anything the CarePath agent could not fix. It reuses what CarePath already computes (see `docs/carepath.md`) and shows it where a clinician is already working, instead of making them open a second app.

All data would be synthetic. The target "EHR" is a mock record page, not a real system.

## Existing patterns (short survey)

- **CDS Hooks.** The standard way for an EHR to ask an outside service for advice. The `patient-view` hook fires when a chart opens and carries the patient's FHIR id; the service returns "cards" (info, warnings, links) the EHR renders itself. This is the cleanest design, but it needs the EHR to be the client. A browser extension is not a CDS Hooks client. ([spec](https://cds-hooks.hl7.org/2.0))
- **SMART on FHIR embedded app.** The EHR launches an app in an iframe with patient context. CarePath already speaks SMART (growth charts). Also needs EHR cooperation.
- **Browser overlays on top of an EHR.** Used when the EHR cannot be changed: a content script reads the page and injects a panel or badge. Fragile, because it depends on the page's markup, and real EHR vendors often restrict it by policy.

## Manifest V3 constraints that matter

- Logic lives in an ephemeral service worker with no DOM; it can be stopped at any time, so keep state in `chrome.storage` and do not rely on long-lived timers or connections. ([known issues](https://developer.chrome.com/docs/extensions/develop/migrate/known-issues))
- No remotely hosted code: all JS must ship in the package. Data can still be fetched from an API.
- The Side Panel API (Chrome 114+) gives a stable place for the UI without touching the page's layout; opening it needs a user gesture, and panels are per tab. ([sidePanel](https://developer.chrome.com/docs/extensions/reference/api/sidePanel.md))
- Host permissions must name the sites the extension runs on. Keep them to the mock EHR origin and the CarePath API origin.
- Content scripts run in an isolated world: fine for reading the DOM, but they cannot read the page's JS variables without injecting a script.

## Detecting the open patient

In order of preference:
1. **URL** (`/patient/123`, or a `?patient=` or FHIR `Patient/123` path). Simplest and most robust; watch for single-page apps changing the URL without a reload (use `chrome.webNavigation` history events or a `MutationObserver`).
2. **A data attribute or banner element** the mock EHR renders (`data-patient-id`). Because we control the mock, we can add this.
3. **Page text** (name and date of birth in the banner), matched to a patient. Brittle and ambiguous; avoid except as a fallback.

Match on an opaque id, not on name. Treat "unknown or changed patient" as clear the panel, never show stale data for the previous patient.

## Alternatives, compared

| Option | Needs EHR changes | Good for | Verdict |
|---|---|---|---|
| Browser extension | No | Showing the idea on any page; the issue as written | MVP |
| CDS Hooks service | Yes (EHR is client) | Real integrations; the standard path | Phase 2: add a `patient-view` endpoint to CarePath, test against the public CDS Hooks sandbox |
| SMART embedded app | Yes | Richer interactive views | Already partly done in CarePath |

Suggested framing: the extension is a demo of the idea, and the CDS Hooks service is the realistic production route. Both can share one "attention items for patient X" API.

## Privacy and HIPAA

- A real deployment would handle protected health information (PHI): it would need a business associate agreement with any vendor, encryption in transit and at rest, access logging, minimum necessary data, and a security review by whoever owns the EHR. A browser extension reading a real EHR page is also likely to violate the EHR's terms or the organization's policy.
- For this project: synthetic data only, a mock EHR, and no real EHR domains in `host_permissions`. State this in the README.
- Design habits worth keeping anyway: send only the patient id (not name or DOB) to the API, authenticate every call, keep nothing in storage after the tab closes, no analytics, no third-party scripts, and never send page contents to an LLM.
- This is not legal advice.

## Realistic MVP (about a weekend or two)

1. **Mock EHR page**: a simple static or small React page with 3 to 4 fake patients, a patient banner with `data-patient-id`, and routes like `/patient/:id` that switch without reload.
2. **API**: one read-only endpoint on CarePath, `GET /api/attention/{patient_id}`, returning a short list (`type`, `severity`, `summary`, `link`) built from existing lab, agent and queue data. Demo token auth.
3. **Extension (MV3)**: content script finds the patient id and sends it to the service worker; the service worker calls the API; a side panel renders the list with a badge count on the toolbar icon. Handles patient switching and "no patient".
4. **Demo**: a short screen recording of switching patients and the panel updating.

## Stack

TypeScript, Vite with a Chrome-extension plugin (for example CRXJS) or plain esbuild, React for the panel (matches CarePath), Playwright with a loaded unpacked extension for tests. The API is FastAPI inside the existing CarePath service. Chrome first; Firefox later (supports MV3 with differences).

## Risks

- **Fragile page detection** on any real EHR; mitigated by only targeting the mock.
- **Looks like a real-PHI tool**: needs clear "synthetic data" labelling to avoid misleading people.
- **Alert fatigue**: a panel that shows too much is ignored. Keep it to the top 3 items, with severity.
- **Wrong-patient display** (stale panel after navigation) is the worst failure; test it explicitly.
- **Store review and distribution**: keep it unpacked or private; publishing needs a privacy policy.
- **Scope creep** into a real clinical decision-support product.

## Open questions for Joe

1. Is the goal a portfolio demo (extension on a mock EHR) or a stepping stone to a CDS Hooks integration? This sets whether phase 2 matters.
2. Should the mock EHR live in the CarePath repo, or be a separate small repo?
3. Which items count as "needs attention" for the first version: only CarePath's existing queue and lab flags, or new rules?
4. Chrome only, or Firefox too?
5. Should the panel allow actions (approve a lab explanation) or stay read-only? Read-only is much safer for a first version.
6. Is a publicly shown demo video fine, given it uses synthetic data only?
