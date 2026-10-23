# Bring the useful next action forward

Status: implemented and published after the selected proposal was expanded by the user to include visual improvements, recommended fixes and product listing requests.
Written against: no Git repository available. Original and release SHA256 snapshots are in research/ux-improvements-2026-10-21/.

## Evidence chain

The prior whole-site audit found that the resource brief action was several screens below the vendor action on mobile. It also verified a contradictory saved label and an indirect toolkit skill CTA. The suggestion mechanism existed but was difficult to find and lacked explicit product/category fields.

## Design decision and reuse

Keep the current identity and compact index. Add the canonical brief action to the existing shared resource-actions group. Reuse native buttons, delegated clipboard behavior, local saved state, category tags, source-qualified facts and existing Netlify form identity/routing. Use native details for optional comparison and review explanation; no new modal or dependencies.

## Implemented scope

1. Shared guide actions, saved label and clipboard feedback/fallback across all 66 guides.
2. Local Saved comparison and complete shortlist export, with an explicit three-source comparison cap.
3. Named Quick look, active mobile category, direct GitHub acquisition and useful field-note next actions.
4. Visible List your product entry points and a private, moderated product submission form.

## Validation and stop conditions

Build, schema, data boundary, attribution and skill checks pass. The production clipboard handler has repeat/fallback/retry tests. Mobile and desktop interactions were exercised. The exact preview artifact was published only after route/asset verification. Live form testing waited for explicit approval and produced one private QA receipt. No public catalog insertion, vendor authentication or new paid service was added.

Full release results and limitations: ../../docs/ux-improvements-2026-10-21.md.
