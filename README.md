# UniFi Network — site ID fix (temporary HACS fork)

Temporary fork of the Home Assistant core `unifi` integration (2026.9.2) carrying one
backported fix, for installations pinned to a core version that predates it.

## Why

UniFi Network 11 changed site IDs from 24-hex ObjectIds to UUIDs. A config entry
created before the change stores the old ID as its unique ID, so setup fails with
`KeyError` in `hub.initialize()` (`sites[unique_id]`) and the integration never loads
again. Upstream issue: home-assistant/core#184129. Upstream fix, merged 2026-10-20:
home-assistant/core#187420 ("Follow UniFi site ID change in Network 11"), included in
core releases after 2026.9.x. If you can update Home Assistant, do that instead and
skip this fork.

## What this fork changes

Exactly the upstream #187420 patch applied to the 2026.9.2 component, nothing else:
when the stored unique ID is a 24-hex ObjectId that no longer exists on the controller,
the site is resolved by its (unchanged, per-controller-unique) name, the config entry
unique ID and the hub/switch device identifiers are migrated to the new UUID in place,
and setup continues. Entity IDs, names, areas, and history are preserved. Ambiguous or
non-matching cases leave the entry untouched and fail as before.

All other code is unmodified Home Assistant core, Apache-2.0 (see LICENSE).
Integration author/codeowner: @Kane610. Fix author: the #187420 contributor.

## Install (HACS)

1. HACS → ⋮ → Custom repositories → add this repository URL, category **Integration**.
2. Install "UniFi Network (site ID fix)".
3. Restart Home Assistant. The existing UniFi entry migrates itself on setup; check the
   log for `UniFi site ... changed ID from ... to ...`.

## Removal (once core is updated past the fix)

1. Update Home Assistant to a release containing #187420.
2. HACS → UniFi Network (site ID fix) → Remove (or delete `custom_components/unifi`).
3. Restart. Core takes over with the already-migrated unique ID; nothing else changes.
