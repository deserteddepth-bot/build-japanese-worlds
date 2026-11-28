#!/usr/bin/env python3
"""Fingerprint a declared dependency DAG; never discover or mutate Blender state."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import uuid

VERSION = "1.0"
MAX_NODES = 10000
MAX_JSON_BYTES = 64 * 1024 * 1024


class GraphError(ValueError):
    pass


def canonical(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise GraphError(f"Non-canonical JSON value: {exc}") from exc


def value_hash(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path):
    def reject(value):
        raise GraphError(f"Nonfinite JSON constant: {value}")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise GraphError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    if Path(path).stat().st_size > MAX_JSON_BYTES:
        raise GraphError("JSON input exceeds the supported 64 MiB limit")
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle, parse_constant=reject, object_pairs_hook=unique)


def json_pointer(value, pointer):
    if not isinstance(pointer, str) or (pointer and not pointer.startswith("/")):
        raise GraphError("JSON pointer must be empty or start with /")
    if not pointer:
        return value
    for token in pointer[1:].split("/"):
        # RFC 6901 escapes only; reject mistakes rather than silently selecting another field.
        for part in token.split("~")[1:]:
            if not part or part[0] not in "01":
                raise GraphError("Invalid JSON pointer escape")
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and token in value:
            value = value[token]
        elif isinstance(value, list) and token.isdigit() and (token == "0" or not token.startswith("0")):
            index = int(token)
            if index >= len(value):
                raise GraphError("JSON pointer index is absent")
            value = value[index]
        else:
            raise GraphError("JSON pointer does not identify an existing value")
    return value


def load_graph(path):
    path = Path(path).resolve()
    spec = load_json(path)
    if not isinstance(spec, dict) or spec.get("schema_version") != VERSION:
        raise GraphError("Graph requires schema_version 1.0")
    if set(spec) - {"schema_version", "graph_id", "nodes", "targets"}:
        raise GraphError("Unknown graph fields")
    if not isinstance(spec.get("graph_id"), str) or not spec["graph_id"].strip():
        raise GraphError("Graph requires a nonempty graph_id")
    raw = spec.get("nodes")
    if not isinstance(raw, list) or not raw or len(raw) > MAX_NODES:
        raise GraphError(f"Graph requires 1..{MAX_NODES} nodes")
    nodes = {}
    for node in raw:
        if not isinstance(node, dict):
            raise GraphError("Each node must be an object")
        identifier = node.get("id")
        if not isinstance(identifier, str) or not identifier.strip() or identifier in nodes:
            raise GraphError("Node IDs must be nonempty and unique")
        kind = node.get("kind")
        if kind not in {"file", "json", "value", "derived"}:
            raise GraphError(f"Unsupported node kind: {identifier}")
        allowed = {"id", "kind", "depends_on", "value"}
        if kind in {"file", "json"}:
            allowed.add("path")
        if kind == "json":
            allowed.add("pointer")
        if set(node) - allowed:
            raise GraphError(f"Unknown fields for node kind: {identifier}")
        parents = node.get("depends_on", [])
        if (not isinstance(parents, list) or any(not isinstance(p, str) or not p for p in parents)
                or len(set(parents)) != len(parents)):
            raise GraphError(f"Invalid or duplicate dependencies: {identifier}")
        if kind in {"file", "json"}:
            if not isinstance(node.get("path"), str) or not node["path"]:
                raise GraphError(f"File/JSON node needs path: {identifier}")
            if kind == "json":
                pointer = node.get("pointer")
                if not isinstance(pointer, str) or (pointer and not pointer.startswith("/")):
                    raise GraphError(f"JSON node needs a valid pointer: {identifier}")
        elif kind == "value" and "value" not in node:
            raise GraphError(f"Value node needs value: {identifier}")
        if kind == "derived" and not parents:
            raise GraphError(f"Derived node needs dependencies: {identifier}")
        nodes[identifier] = node
    for identifier, node in nodes.items():
        if any(parent not in nodes for parent in node.get("depends_on", [])):
            raise GraphError(f"Unknown dependency: {identifier}")
    # Kahn's algorithm avoids recursion limits and establishes the whole DAG, not just targets.
    incoming = {i: len(n.get("depends_on", [])) for i, n in nodes.items()}
    children = {i: [] for i in nodes}
    for identifier, node in nodes.items():
        for parent in node.get("depends_on", []):
            children[parent].append(identifier)
    queue = sorted(i for i, count in incoming.items() if count == 0)
    order = []
    while queue:
        identifier = queue.pop()
        order.append(identifier)
        for child in sorted(children[identifier]):
            incoming[child] -= 1
            if incoming[child] == 0:
                queue.append(child)
    if len(order) != len(nodes):
        raise GraphError("Dependency graph contains a cycle")
    return path, spec, nodes, order, children


def evaluate_graph(path, targets=None):
    path, spec, nodes, order, children = load_graph(path)
    if targets is None:
        targets = spec.get("targets", sorted(i for i in nodes if not children[i]))
    if (not isinstance(targets, list) or not targets
            or any(not isinstance(i, str) or i not in nodes for i in targets)
            or len(set(targets)) != len(targets)):
        raise GraphError("Targets must be a nonempty array of unique existing node IDs")
    targets = sorted(targets)
    records = {}
    source_paths = []
    for identifier in order:
        node = nodes[identifier]
        kind = node["kind"]
        parents = sorted(node.get("depends_on", []))
        own = {"id": identifier, "kind": kind, "parameters": node.get("value"),
               "depends_on": parents}
        record = {"id": identifier, "kind": kind, "depends_on": parents,
                  "status": "ready", "reasons": [], "own_digest": None,
                  "dependency_digest": None}
        if kind in {"file", "json"}:
            source = Path(node["path"])
            if not source.is_absolute():
                source = path.parent / source
            source = source.resolve()
            source_paths.append(str(source))
            own["path"] = str(source)
            record["source_path"] = str(source)
            try:
                if not source.is_file():
                    raise OSError("Source is not a readable regular file")
                record["source_file_sha256"] = file_hash(source)
                if kind == "json":
                    own["pointer"] = node["pointer"]
                    record["pointer"] = node["pointer"]
                    own["selected_value"] = json_pointer(load_json(source), node["pointer"])
                else:
                    own["content_sha256"] = record["source_file_sha256"]
            except (OSError, ValueError) as exc:
                record["status"] = "blocked"
                record["reasons"].append(f"Source unavailable or invalid: {exc}")
        if record["status"] == "ready":
            record["own_digest"] = value_hash(own)
        bad_parents = [p for p in parents if records[p]["status"] != "ready"]
        if bad_parents:
            record["status"] = "blocked"
            record["reasons"].append("Blocked dependencies: " + ", ".join(bad_parents))
        if record["status"] == "ready":
            record["dependency_digest"] = value_hash({
                "method": VERSION, "own": record["own_digest"],
                "parents": {p: records[p]["dependency_digest"] for p in parents}})
        records[identifier] = record
    closure, todo = set(), list(targets)
    while todo:
        identifier = todo.pop()
        if identifier not in closure:
            closure.add(identifier)
            todo.extend(nodes[identifier].get("depends_on", []))
    ready = all(records[i]["status"] == "ready" for i in targets)
    dep_digest = value_hash({"method": VERSION, "graph_id": spec["graph_id"],
                            "targets": {i: records[i]["dependency_digest"] for i in targets}}) if ready else None
    return {
        "schema_version": VERSION, "tool": "dependency_graph", "tool_version": VERSION,
        "graph_id": spec["graph_id"], "graph_path": str(path),
        "graph_definition_sha256": file_hash(path), "targets": targets,
        "target_closure": sorted(closure), "status": "ready" if ready else "blocked",
        "dependency_digest": dep_digest, "nodes": [records[i] for i in sorted(records)],
        "source_paths": sorted(set(source_paths)),
        "limitations": [
            "Only explicitly declared dependencies are covered; no Blender state is discovered.",
            "A JSON pointer covers only its selected value. Metadata outside it is deliberately excluded.",
            "File hashes describe bytes read during this run, not unsaved UI state or future changes.",
            "A ready dependency snapshot establishes input availability, not a passing scene-quality check."]}


def compare(previous, current):
    if (not isinstance(previous, dict) or previous.get("schema_version") != VERSION
            or previous.get("tool") != "dependency_graph"
            or previous.get("graph_id") != current["graph_id"]):
        raise GraphError("Baseline must be a compatible snapshot of the same graph")
    rows = previous.get("nodes")
    if not isinstance(rows, list) or any(not isinstance(n, dict) or not isinstance(n.get("id"), str) for n in rows):
        raise GraphError("Malformed baseline nodes")
    before = {n["id"]: n for n in rows}
    if len(before) != len(rows):
        raise GraphError("Duplicate baseline IDs")
    after = {n["id"]: n for n in current["nodes"]}
    common = before.keys() & after.keys()
    changed = sorted(i for i in common if before[i].get("own_digest") != after[i]["own_digest"]
                     or before[i].get("status") != after[i]["status"])
    affected = sorted(i for i in common if before[i].get("dependency_digest") != after[i]["dependency_digest"]
                      or before[i].get("status") != after[i]["status"])
    return {"directly_changed": changed, "affected": affected,
            "added": sorted(after.keys() - before.keys()), "removed": sorted(before.keys() - after.keys()),
            "unchanged": sorted(i for i in common if i not in affected and after[i]["status"] == "ready"),
            "blocked": sorted(i for i in after if after[i]["status"] != "ready"),
            "same_target_digest": bool(current["dependency_digest"])
                                  and previous.get("dependency_digest") == current["dependency_digest"]}


def verify_snapshot(path, expected_digest=None):
    """Recompute current declared inputs. Return errors plus current snapshot for gate integration."""
    previous = load_json(path)
    if (not isinstance(previous, dict) or previous.get("tool") != "dependency_graph"
            or previous.get("schema_version") != VERSION or previous.get("tool_version") != VERSION
            or not isinstance(previous.get("graph_path"), str) or not previous["graph_path"]
            or not isinstance(previous.get("targets"), list) or not previous["targets"]):
        raise GraphError("Unsupported or malformed dependency snapshot")
    current = evaluate_graph(previous["graph_path"], previous["targets"])
    errors = []
    if current["graph_id"] != previous.get("graph_id"):
        errors.append("Dependency graph identity changed")
    if current["status"] != "ready":
        errors.append("Current dependency targets are blocked")
    if previous.get("status") != "ready" or not previous.get("dependency_digest"):
        errors.append("Stored dependency snapshot was not ready")
    if current["dependency_digest"] != previous.get("dependency_digest"):
        errors.append("Declared dependency inputs changed since the snapshot")
    if expected_digest is not None and current["dependency_digest"] != expected_digest:
        errors.append("Current dependency digest differs from the required scope")
    return errors, current


def write_fresh(path, data, protected):
    path = Path(path)
    if path.suffix.lower() != ".json" or path.is_symlink():
        raise GraphError("Output must be a non-symlink .json path")
    resolved = path.resolve()
    if resolved in {Path(p).resolve() for p in protected if p}:
        raise GraphError("Output would replace an input or tool")
    if path.exists():
        raise GraphError("Output already exists; use a fresh operation path")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".dependency-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        # Hard-link publish is atomic and refuses races that create the destination.
        os.link(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--baseline")
    parser.add_argument("--target", action="append")
    parser.add_argument("--scene-revision", required=True)
    parser.add_argument("--contract-version", required=True)
    args = parser.parse_args(argv)
    try:
        if not args.scene_revision.strip() or not args.contract_version.strip():
            raise GraphError("Scope fields must be nonempty")
        result = evaluate_graph(args.graph, args.target)
        result["run"] = {"id": str(uuid.uuid4()), "status": "completed"}
        result["scope"] = {"scene_revision": args.scene_revision,
                           "contract_version": args.contract_version,
                           "dependency_digest": result["dependency_digest"]}
        if args.baseline:
            result["comparison"] = compare(load_json(args.baseline), result)
        protected = [args.graph, args.baseline, __file__] + result["source_paths"]
        write_fresh(args.output, result, protected)
        print(json.dumps({"output": str(Path(args.output).resolve()), "status": result["status"],
                          "dependency_digest": result["dependency_digest"]}))
        return 0 if result["status"] == "ready" else 3
    except (OSError, ValueError) as exc:
        print(f"dependency_graph: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
