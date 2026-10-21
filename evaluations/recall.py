#!/usr/bin/env python3
"""Report recall on a fixed synthetic set; a completed run is not a pass claim."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent


def evaluate_heldout(module):
    """Independent-agent synthetic queries frozen before either runtime was run."""
    raw = (HERE / "heldout_retrieval.json").read_bytes()
    cases = json.loads(raw)
    with tempfile.TemporaryDirectory(prefix="mixed-topic-evaluation-") as temporary:
        root = Path(temporary).resolve()
        (root / "docs").mkdir()
        (root / "docs/evidence.md").write_text(json.dumps(cases["records"]), encoding="utf-8")
        module.Graph.init(root, "Exercise independent mixed-topic synthetic queries", ["docs"])
        graph = module.Graph(root)
        receipt = graph.add({"key": "seed", "base": graph.prepare()["base"],
                             "records": [{**row, "sources": ["docs/evidence.md"]} for row in cases["records"]],
                             "edges": cases["edges"]})
        names = {rid: name for name, rid in receipt["record_ids"].items()}
        positive, negative = [], []
        for case in cases["positive_queries"]:
            result = graph.query(case["query"], limit=5, max_bytes=16384)
            returned = [names[row["id"]] for row in result["records"]]
            positive.append({**case, "found_top5": case["expected"] in returned,
                             "returned": returned, "truncated": result["truncated"],
                             "retrieval": [row.get("retrieval", {}) for row in result["records"]]})
        for query in cases["negative_queries"]:
            result = graph.query(query, limit=5, max_bytes=16384)
            negative.append({"query": query, "empty": not result["records"],
                             "returned": [names[row["id"]] for row in result["records"]],
                             "truncated": result["truncated"],
                             "retrieval": [row.get("retrieval", {}) for row in result["records"]]})
        return {"cases_sha256": hashlib.sha256(raw).hexdigest(),
                "positive_top5": {"hits": sum(row["found_top5"] for row in positive), "total": len(positive)},
                "negative_empty": {"correct": sum(row["empty"] for row in negative), "total": len(negative)},
                "positive_cases": positive, "negative_cases": negative,
                "limit": "Independent agent authored synthetic cases before seeing the rule; no external or human benchmark"}


def evaluate(runtime):
    spec = importlib.util.spec_from_file_location("evaluated_graph", runtime)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases = json.loads((HERE / "recall_cases.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="recall-evaluation-") as temporary:
        root = Path(temporary).resolve()
        (root / "docs").mkdir()
        (root / "docs" / "evidence.md").write_text(
            "Synthetic evidence for diagnostic cases.\n" + json.dumps(cases["records"]), encoding="utf-8")
        module.Graph.init(root, "Exercise synthetic retrieval cases", ["docs"])
        graph = module.Graph(root)
        records = [{**row, "sources": ["docs/evidence.md"]} for row in cases["records"]]
        receipt = graph.add({"key": "seed", "base": graph.prepare()["base"],
                             "records": records, "edges": cases["edges"]})
        ids = receipt["record_ids"]
        correction = graph.add({"key": "correct", "base": graph.prepare()["base"],
                                "records": [{**cases["correction"], "sources": ["docs/evidence.md"]}],
                                "changes": [{"action": "supersede", "target": ids["csv_wrong"], "replacement": "csv_correct"}],
                                "edges": [{"from": "csv_correct", "to": ids["csv_observation"], "type": "derived_from"}]})
        ids.update(correction["record_ids"])
        positive = []
        for case in cases["positive_queries"]:
            result = graph.query(case["query"], limit=5, max_bytes=16384)
            returned = [row["id"] for row in result["records"] if row["lifecycle"] == "active"]
            positive.append({**case, "found_top5": ids[case["expected"]] in returned,
                             "returned_ids": returned, "truncated": result["truncated"]})
        negative = []
        for query in cases["negative_queries"]:
            result = graph.query(query, limit=5, max_bytes=16384)
            negative.append({"query": query, "empty": not result["records"]})
        hits = sum(row["found_top5"] for row in positive)
        empty = sum(row["empty"] for row in negative)
        challenges = json.loads((HERE / "precision_challenges.json").read_text(encoding="utf-8"))
        challenge_results = []
        for query in challenges["queries"]:
            result = graph.query(query, limit=5, max_bytes=16384)
            challenge_results.append({"query": query, "returned_count": len(result["records"]),
                                      "matched_terms": [row.get("retrieval", {}).get("matched_terms", []) for row in result["records"]]})
        return {"diagnostic_only": True, "positive_top5": {"hits": hits, "total": len(positive)},
                "negative_empty": {"correct": empty, "total": len(negative)},
                "positive_cases": positive, "negative_cases": negative,
                "followup_precision_challenges": challenge_results,
                "heldout_mixed_topics": evaluate_heldout(module),
                "limit": "Author-created synthetic set; no semantic recall, human demand or productivity guarantee"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, default=HERE.parent / "skills/project-memory/scripts/graph.py")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.runtime), indent=2))
