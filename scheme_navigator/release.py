"""Immutable knowledge-base release loading and content fingerprints."""

import hashlib
import json
import re
from pathlib import Path

from .catalog import DEFAULT_CATALOG_PATH, DEFAULT_SCHEMA_PATH, validate_catalog


RELEASES_DIR = DEFAULT_CATALOG_PATH.parent / "releases"


class ReleaseValidationError(ValueError):
    """Raised when a release manifest or its content hashes are invalid."""


def _sha256(contents):
    return hashlib.sha256(contents).hexdigest()


def _canonical_hash(value):
    contents = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return _sha256(contents)


def source_version_id(source):
    return f"{source['id']}:{_canonical_hash(source)[:16]}"


def current_release_info():
    catalog_bytes = DEFAULT_CATALOG_PATH.read_bytes()
    schema_bytes = DEFAULT_SCHEMA_PATH.read_bytes()
    catalog = json.loads(catalog_bytes.decode("utf-8"))
    schema = json.loads(schema_bytes.decode("utf-8"))
    validate_catalog(catalog, schema)
    return {
        "release_id": f"v{catalog['catalog_version']}",
        "catalog_version": catalog["catalog_version"],
        "schema_version": catalog["schema_version"],
        "catalog_sha256": _sha256(catalog_bytes),
        "schema_sha256": _sha256(schema_bytes),
        "source_versions": {
            source["id"]: source_version_id(source)
            for source in catalog["sources"]
        },
    }


def load_release(release_id):
    if not isinstance(release_id, str) or re.fullmatch(r"v\d+\.\d+\.\d+", release_id) is None:
        raise ReleaseValidationError(f"Invalid release identifier: {release_id!r}")
    release_dir = RELEASES_DIR / release_id
    try:
        manifest_bytes = (release_dir / "release.json").read_bytes()
        catalog_bytes = (release_dir / "catalog.json").read_bytes()
        schema_bytes = (release_dir / "schema.json").read_bytes()
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        catalog = json.loads(catalog_bytes.decode("utf-8"))
        schema = json.loads(schema_bytes.decode("utf-8"))
    except OSError as error:
        raise ReleaseValidationError(f"Cannot read release {release_id}: {error}") from error
    except json.JSONDecodeError as error:
        raise ReleaseValidationError(f"Invalid JSON in release {release_id}: {error}") from error

    if manifest.get("release_id") != release_id:
        raise ReleaseValidationError(
            f"Release manifest ID does not match requested release {release_id}."
        )
    expected_hashes = manifest.get("sha256", {})
    for filename, contents in (
        ("catalog.json", catalog_bytes),
        ("schema.json", schema_bytes),
    ):
        if expected_hashes.get(filename) != _sha256(contents):
            raise ReleaseValidationError(f"Release hash mismatch: {filename}")
    try:
        validate_catalog(catalog, schema)
    except ValueError as error:
        raise ReleaseValidationError(
            f"Invalid catalogue in release {release_id}: {error}"
        ) from error
    return {
        "manifest": manifest,
        "catalog": catalog,
        "schema": schema,
        "catalog_sha256": _sha256(catalog_bytes),
        "schema_sha256": _sha256(schema_bytes),
    }
