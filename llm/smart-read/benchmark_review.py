"""Prepare a supplemental blind development queue or validate an independent submission."""

import argparse
import hashlib
import json
import random
import subprocess
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path, PurePosixPath

from benchmark import DATA
from benchmark_joint import file_hash
from benchmark_joint_report import load

FIELDS = {"schema", "item", "query_id", "repo", "query", "path", "start", "end", "source_sha256"}
ROLES = {"implementation", "caller", "consumer", "execution", "contract", "upstream", "downstream",
         "verification", "error_origin"}
LABELS = {"direct", "alternative", "supporting", "related", "irrelevant", "misleading", "unresolved"}
SEED = "w40-blind-v1"


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def source_reader(corpus, manifest):
    def git(repo, *args):
        return subprocess.check_output(["git", "-C", str(corpus / repo), *args])

    @cache
    def paths(repo):
        rev = manifest[repo]["revision"]
        check(PurePosixPath(repo).parts == (repo,) and repo not in {".", ".."}, "invalid repository name")
        check(git(repo, "rev-parse", "HEAD").decode().strip() == rev, f"{repo}: wrong revision")
        return {p.decode() for entry in git(repo, "ls-tree", "-rz", rev).split(b"\0") if entry
                for meta, p in (entry.split(b"\t", 1),) if meta.startswith((b"100644 ", b"100755 "))}

    @cache
    def file(repo, path):
        check(repo in manifest and isinstance(path, str) and path in paths(repo)
              and not PurePosixPath(path).is_absolute() and ".." not in PurePosixPath(path).parts,
              f"not a pinned regular source file: {repo}:{path}")
        raw = git(repo, "show", f"{manifest[repo]['revision']}:{path}")
        return hashlib.sha256(raw).hexdigest(), len(raw.decode("utf-8").splitlines())

    def span(repo, entry):
        path, start, end = (entry[k] for k in ("path", "start", "end"))
        digest, count = file(repo, path)
        check(type(start) is type(end) is int and 1 <= start <= end <= count
              and entry["source_sha256"] == digest, f"source mismatch: {repo}:{path}:{start}-{end}")
        return path, start, end

    return file, span


def validate_packet(rows, span):
    items, queries, seen = {}, {}, set()
    for row in rows:
        check(set(row) == FIELDS and row["schema"] in {"w30-v1", SEED}, "non-blind packet fields")
        item, qid = row["item"], row["query_id"]
        check(isinstance(item, str) and len(item) == 64 and all(c in "0123456789abcdef" for c in item)
              and item not in items, "invalid or duplicate item")
        repo_query = row["repo"], row["query"]
        check(queries.setdefault(qid, repo_query) == repo_query, "query metadata changed")
        key = qid, *span(row["repo"], row)
        check(key not in seen, f"duplicate query/range: {key}")
        seen.add(key)
        items[item] = row
    return items, queries, seen


def supplement(base, history, control, scoped, file):
    indexed = control["indexing"]
    found, sources, gaps = defaultdict(set), {}, Counter()

    def add(qid, span, origin):
        p, a, b = span
        if 1 <= a <= b:
            found[qid, p, a, b].add(origin)

    for qid, changes in history["displacements"].items():
        for arm, change in changes.items():
            for side in ("displaced", "displacing"):
                for entry in change[side]:
                    add(qid, entry["span"], arm + ":" + side)
    for row in history["rows"]:
        qid, repo = row["id"], row["repo"]
        sources[qid] = repo, row["query"]
        for name in ("identifier-tier", "drop-lexical", "jina-maxsim-20", "jina-maxsim-50"):
            arm = row["arms"][name]
            for kind in ("ranges", "displayed"):
                for span in arm[kind][:5]:
                    add(qid, span, name + ":" + kind)
        for target in row["targets"]:
            path, start, end = target
            if not any(p == path and a <= start <= end <= b for p, a, b, *_ in indexed[repo]["chunk_ids"].values()):
                for p, a, b, *_ in scoped["indexing"][repo]["chunk_ids"].values():
                    if p == path and a <= start <= end <= b:
                        add(qid, (p, a, b), "wider-scope")
            add(qid, target, "legacy-anchor-not-sufficiency")
    output, private = [], {}
    for key, origins in sorted(found.items()):
        if key in base:
            continue
        qid, path, start, end = key
        repo, query = sources[qid]
        item = hashlib.sha256(json.dumps([SEED, *key]).encode()).hexdigest()
        output.append(dict(schema=SEED, item=item, query_id=qid, repo=repo, query=query, path=path,
                           start=start, end=end, source_sha256=file(repo, path)[0]))
        private[item] = sorted(origins)
        gaps.update(origins)
    random.Random(SEED).shuffle(output)
    return output, dict(provenance=private, missing_by_origin=dict(gaps),
                        audited_ranges=len(found), already_present=len(found.keys() & base))


def validate_submission(rows, items, queries, manifest, span):
    seen, reviewers, labels = set(), set(), Counter()
    for row in rows:
        reviewers.add(row["reviewer"])
        qid = row["query_id"]
        repo, _ = queries[qid]
        check(row["family"] == manifest[repo]["family"] and row["revision"] == manifest[repo]["revision"],
              "submission snapshot mismatch")
        check(isinstance(row["reason"], str) and row["reason"].strip(), "missing rationale")
        key = row.get("item", qid)
        check(key not in seen, "duplicate judgment")
        seen.add(key)
        if "item" in row:
            item = items[key]
            check(qid == item["query_id"] and span(repo, row["range"]) == span(repo, item)
                  and row["label"] in LABELS, "invalid item judgment")
            check(type(row["sufficient_as_shown"]) is bool and type(row["uncertain"]) is bool,
                  "missing sufficiency or uncertainty")
            roles = row["roles"]
            check(isinstance(roles, list) and set(roles) <= ROLES and len(set(roles)) == len(roles),
                  "invalid evidence roles")
            ranges = [span(repo, s) for s in row["minimum_spans"]]
            if row["sufficient_as_shown"]:
                p, a, b = span(repo, item)
                check(row["label"] in {"direct", "alternative"} and roles and ranges
                      and all(x == p and a <= l <= h <= b for x, l, h in ranges),
                      "sufficiency requires supporting source within the shown excerpt")
            labels[row["label"]] += 1
            continue
        check(row["status"] in {"answerable", "verified_absence", "out_of_scope", "unresolved"}
              and isinstance(row["scope"], str) and row["scope"].strip(), "missing query disposition/scope")
        alternatives = row["alternatives"]
        check(isinstance(alternatives, list) and bool(alternatives) == (row["status"] == "answerable"),
              "answerable queries require at least one compatible set")
        for alt in alternatives:
            check(alt["required"] and set(alt["required"]) | set(alt["optional"]) <= ROLES
                  and not set(alt["required"]) & set(alt["optional"]), "invalid required/optional roles")
            for ranges in (*alt["required"].values(), *alt["optional"].values()):
                check(isinstance(ranges, list) and ranges, "empty role evidence")
                for entry in ranges:
                    span(repo, entry)
            for edge in alt["relationships"]:
                check(all(isinstance(edge[k], str) and edge[k].strip() for k in ("kind", "method")),
                      "relationship needs a kind and verification method")
                for endpoint in ("from", "to", "evidence"):
                    span(repo, edge[endpoint])
    check(len(reviewers) == 1 and all(isinstance(r, str) and r.strip() for r in reviewers),
          "expected one nonempty reviewer ID per submission")
    count = sum(labels.values())
    return dict(item_judgments=count, unsubmitted_items=len(items) - count, labels=dict(labels),
                query_judgments=len(rows) - count, unsubmitted_queries=len(queries) - len(rows) + count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("packet", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare", nargs=4, type=Path, metavar=("HISTORY", "CONTROL", "SCOPE", "OUT"))
    action.add_argument("--validate", nargs=2, type=Path, metavar=("MANIFEST", "SUBMISSION"))
    args = parser.parse_args()
    base = records(args.packet)
    if args.prepare:
        historical, controls, scope, out = args.prepare
        manifest = {k: dict(family=k, revision=v["revision"]) for k, v in load(DATA / "v3/repos.json").items()
                    if v["split"] == "dev"}
        file, span = source_reader(args.corpus, manifest)
        items, queries, keys = validate_packet(base, span)
        history, control, scoped = map(load, (historical, controls, scope))
        pinned = load(DATA / "v3/relevance-intelligence-results.json")
        check(file_hash(args.packet) == pinned["review"]["sha256"] == history["review"]["sha256"]
              and len(items) == pinned["review"]["items"] and items.keys() == history["review"]["audit"].keys(),
              "historical packet or review trace changed")
        check(file_hash(controls) == history["metadata"]["control_sha256"]
              and file_hash(historical) == pinned["raw_sha256"][historical.name]
              and control["manifest"] == scoped["manifest"]
              and control["engine_sha256"] == scoped["engine_sha256"]
              and {r["id"]: (r["repo"], r["query"]) for r in history["rows"]} == queries,
              "development input mismatch")
        extra, private = supplement(keys, history, control, scoped, file)
        origins = history["review"]["audit"] | private.pop("provenance")
        items, provenance = [], {}
        for row in base + extra:
            item = hashlib.sha256(f"{SEED}:{row['item']}".encode()).hexdigest()
            items.append(row | dict(schema=SEED, item=item))
            provenance[item] = dict(original=row["item"], origins=origins[row["item"]])
        random.Random(SEED).shuffle(items)
        validate_packet(items, span)
        out.mkdir(mode=0o700)
        blind = out / "blind"
        blind.mkdir()
        packet = blind / "packet.jsonl"
        with packet.open("x") as stream:
            for row in items:
                stream.write(json.dumps(row) + "\n")
        (blind / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        summary = dict(base_items=len(base), supplemental_items=len(extra), queries=len(queries),
                       independently_reviewed_items=0, independently_reviewed_queries=0,
                       packet_sha256=file_hash(packet), scope_sha256=file_hash(scope),
                       items_by_repo=dict(Counter(r["repo"] for r in items)))
        (out / "private.json").write_text(json.dumps(summary | private | dict(provenance=provenance), indent=2) + "\n")
    else:
        manifest_path, submission = args.validate
        manifest = load(manifest_path)
        _, span = source_reader(args.corpus, manifest)
        items, queries, _ = validate_packet(base, span)
        summary = validate_submission(records(submission), items, queries, manifest, span)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
