#!/usr/bin/env python3
"""Data quality checks (T-096, stdlib + psql): orphans, evidence gaps, derived integrity, ledger."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db  # noqa: E402
from config import db_config, masked_config  # noqa: E402


def scalar(cfg, sql):
    raw = db.query(cfg, sql)
    return raw.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--database", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg = db_config(args, None)
    checks = {}
    checks["assertions_without_evidence"] = int(scalar(cfg, "SELECT count(*) FROM knowledge.assertion a WHERE NOT EXISTS (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.assertion_id=a.assertion_id);"))
    checks["orphan_canonical"] = int(scalar(cfg, "SELECT count(*) FROM governance.canonical_revision cr WHERE cr.target_kind='assertion' AND NOT EXISTS (SELECT 1 FROM knowledge.assertion a WHERE a.assertion_id::text=cr.target_id);"))
    checks["orphan_derived_items"] = int(scalar(cfg, "SELECT count(*) FROM derived.derived_item di WHERE NOT EXISTS (SELECT 1 FROM derived.derived_snapshot ds WHERE ds.snapshot_id=di.snapshot_id);"))
    checks["assertion_state_mismatch"] = int(scalar(cfg, "SELECT count(*) FROM knowledge.assertion a WHERE a.state='accepted' AND NOT EXISTS (SELECT 1 FROM governance.canonical_revision cr WHERE cr.target_kind='assertion' AND cr.target_id=a.assertion_id::text AND cr.state='active');"))
    checks["evidence_duplicates"] = int(scalar(cfg, "SELECT count(*) FROM (SELECT version_id, span_id, fingerprint FROM evidence.evidence GROUP BY 1,2,3 HAVING count(*) > 1) t;"))
    checks["snapshots_without_manifest"] = int(scalar(cfg, "SELECT count(*) FROM derived.derived_snapshot ds LEFT JOIN derived.export_manifest m USING(snapshot_id) WHERE m.snapshot_id IS NULL;"))
    ledger = scalar(cfg, "SELECT to_regclass('admin.schema_migration') IS NOT NULL;")
    checks["migration_ledger_present"] = ledger == "t"
    checks["migration_count"] = int(scalar(cfg, "SELECT count(*) FROM admin.schema_migration;")) if checks["migration_ledger_present"] else 0
    # ledger vs migration files (checksum drift)
    ledger_missing = []
    try:
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        mig_dir = os.path.join(repo, "migrations")
        if checks["migration_ledger_present"]:
            for name in sorted(os.listdir(mig_dir)):
                if not name.endswith(".sql"):
                    continue
                version = name.split("_")[0]
                cnt = scalar(cfg, "SELECT count(*) FROM admin.schema_migration WHERE version='" + version + "';")
                if cnt.strip() != "1":
                    ledger_missing.append(name)
    except OSError:
        pass
    checks["ledger_missing_migrations"] = ledger_missing
    critical = checks["orphan_canonical"] + checks["orphan_derived_items"] + checks["assertion_state_mismatch"] + len(ledger_missing)
    result = {"db": masked_config(cfg), "checks": checks, "critical_issues": critical,
              "ok": critical == 0,
              "note": "evidence/duplicate/manifest warnings are quality warnings; state mismatch and ledger gaps are critical"}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({"ok": result["ok"], "critical": critical, "checks": checks}, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
