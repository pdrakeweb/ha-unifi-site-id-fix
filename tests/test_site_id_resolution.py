"""Standalone tests for the #187420 site-ID resolution rules.

Mirrors _async_update_site_unique_id decision logic without an HA harness:
migrate only when old ID is a 24-hex ObjectId, a site with the configured
name exists, its ID is a UUID, and no other entry already uses that ID.
Run: python3 -m pytest tests/  (or plain python3 tests/test_site_id_resolution.py)
"""

import re

OBJECT_ID = re.compile(r"[0-9a-f]{24}")
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")

OLD = "5de173760711332ad83b916a"
NEW = "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d"


def resolve(old_id, site_name, sites, taken_ids=()):
    """sites: {name: site_id}. Returns the ID setup should use."""
    if old_id in sites.values():
        return old_id
    if not OBJECT_ID.fullmatch(old_id):
        return old_id
    new_id = sites.get(site_name)
    if new_id is None or not UUID.fullmatch(new_id):
        return old_id
    if new_id in taken_ids:
        return old_id
    return new_id


def test_migrates_single_site():
    assert resolve(OLD, "default", {"default": NEW}) == NEW


def test_old_id_present_unchanged():
    assert resolve(OLD, "default", {"default": OLD}) == OLD


def test_no_site_with_configured_name():
    assert resolve(OLD, "default", {"other": NEW}) == OLD


def test_new_id_already_configured():
    assert resolve(OLD, "default", {"default": NEW}, taken_ids={NEW}) == OLD


def test_old_id_not_object_id():
    assert resolve(NEW, "default", {"default": NEW}) == NEW
    other = "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d"
    assert resolve(other, "default", {"default": NEW}) == other


def test_new_id_not_uuid():
    assert resolve(OLD, "default", {"default": "6f0a1b2c3d4e5f6a7b8c9d0e"}) == OLD


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
