# -*- coding: utf-8 -*-
"""
Exports JSON/NDJSON snapshots for PeopleWise.
- Reads DATABASE_URL from env (e.g., postgresql+psycopg://user:pass@localhost:5433/peoplewise_db)
- Writes to data_snapshots/ in the exact structure requested.
- Produces manifest.json with counts and sha256 checksums.
"""
from __future__ import annotations

import os
import gzip
import json
import hashlib
import pathlib
import typing as t
import psycopg

from datetime import date, datetime, timezone
from decimal import Decimal
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]  # repo root
OUT = ROOT / "data_snapshots"
OUT.mkdir(parents=True, exist_ok=True)


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    opener = gzip.open if p.suffix == ".gz" else open  # type: ignore
    with opener(p, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _json_default(o):
    if isinstance(o, (datetime, date)):
        return o.isoformat()
    if isinstance(o, Decimal):
        return float(o)
    if isinstance(o, uuid.UUID):
        return str(o)
    return str(o)


def dump_json(path: pathlib.Path, obj: t.Any) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=_json_default)
    return 0


def dump_ndjson_gz(path: pathlib.Path, rows: t.Iterable[dict]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with gzip.open(path, "wt", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, default=_json_default) + "\n")
            count += 1
    return count


def q_all_dicts(cur, sql: str, params: dict | None = None) -> t.Iterable[dict]:
    cur.execute(sql, params or {})
    cols = [c.name for c in cur.description]
    for row in cur:
        yield {cols[i]: row[i] for i in range(len(cols))}


def existing_columns(cur, table: str, candidates: list[str]) -> list[str]:
    """Return the subset of candidate columns that actually exist on `table`."""
    cur.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = %s
    """, (table,))
    have = {r[0] for r in cur.fetchall()}
    cols = [c for c in candidates if c in have]
    if not cols:
        cols = [next(iter(have))] if have else []
    return cols


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def main():
    dsn = os.getenv("DATABASE_URL") or os.getenv("PEOPLEWISE_DB_URL")
    if not dsn:
        raise SystemExit("Set DATABASE_URL (e.g., postgresql+psycopg://user:pass@localhost:5433/peoplewise_db)")
    # psycopg expects postgresql:// scheme (no '+psycopg')
    dsn = dsn.replace("postgresql+psycopg://", "postgresql://")

    manifest: dict[str, t.Any] = {
        "generated_at": now_iso(),
        "items": []
    }

    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            # ---------- employees (NDJSON) — redact sensitive ----------
            employees_path = OUT / "employees.ndjson.gz"
            emp_sql = """
                SELECT
                  e.employee_id,
                  e.first_name,
                  LEFT(e.last_name, 1) AS last_initial,
                  d.dept_name AS department,
                  j.job_title AS title,
                  e.hire_date
                FROM employee e
                LEFT JOIN department d ON d.department_id = e.department_id
                LEFT JOIN job j ON j.job_id = e.job_id
                ORDER BY e.employee_id
            """
            emp_count = dump_ndjson_gz(employees_path, q_all_dicts(cur, emp_sql))
            manifest["items"].append({
                "path": str(employees_path),
                "rows": emp_count,
                "checksum": sha256_file(employees_path),
                "format": "ndjson.gz",
                "table": "employee",
            })

            # ---------- departments (JSON array) ----------
            dept_path = OUT / "departments.json"
            dept_sql = "SELECT department_id, dept_name FROM department ORDER BY department_id"
            departments = list(q_all_dicts(cur, dept_sql))
            dump_json(dept_path, departments)
            manifest["items"].append({
                "path": str(dept_path),
                "rows": len(departments),
                "checksum": sha256_file(dept_path),
                "format": "json",
                "table": "department",
            })

            # ---------- jobs (JSON array) ----------
            jobs_path = OUT / "jobs.json"
            jobs_sql = "SELECT job_id, job_title FROM job ORDER BY job_id"
            jobs = list(q_all_dicts(cur, jobs_sql))
            dump_json(jobs_path, jobs)
            manifest["items"].append({
                "path": str(jobs_path),
                "rows": len(jobs),
                "checksum": sha256_file(jobs_path),
                "format": "json",
                "table": "job",
            })

            # ---------- policies (schema-aware) ----------
            pol_dir = OUT / "policies"

            # leave_types — your actual columns (no accrual_rate / carryover_limit)
            lt_path = pol_dir / "leave_types.json"
            lt_cols = existing_columns(cur, "leave_type", [
                "leave_type_id", "code", "name",
                "is_paid", "requires_approval",
                "carryover_allowed", "max_carryover_days",
                "created_at", "updated_at"
            ])
            if lt_cols:
                lt_order = "leave_type_id" if "leave_type_id" in lt_cols else lt_cols[0]
                lt_sql = f"SELECT {', '.join(lt_cols)} FROM leave_type ORDER BY {lt_order}"
                leave_types = list(q_all_dicts(cur, lt_sql))
                dump_json(lt_path, leave_types)
                manifest["items"].append({
                    "path": str(lt_path),
                    "rows": len(leave_types),
                    "checksum": sha256_file(lt_path),
                    "format": "json",
                    "table": "leave_type",
                })

            # leave_policies (will include only cols that exist)
            lp_path = pol_dir / "leave_policies.json"
            lp_cols = existing_columns(cur, "leave_policy", [
                "leave_policy_id", "name", "description", "leave_type_id", "effective_date", "status"
            ])
            if lp_cols:
                lp_order = "leave_policy_id" if "leave_policy_id" in lp_cols else lp_cols[0]
                lp_sql = f"SELECT {', '.join(lp_cols)} FROM leave_policy ORDER BY {lp_order}"
                leave_policies = list(q_all_dicts(cur, lp_sql))
                dump_json(lp_path, leave_policies)
                manifest["items"].append({
                    "path": str(lp_path),
                    "rows": len(leave_policies),
                    "checksum": sha256_file(lp_path),
                    "format": "json",
                    "table": "leave_policy",
                })

            # holiday_calendar (schema-aware)
            hc_path = pol_dir / "holiday_calendar.json"
            hc_cols = existing_columns(cur, "holiday_calendar", [
                "id", "region", "holiday_date", "name", "country", "observed_date"
            ])
            if hc_cols:
                hc_order = "holiday_date" if "holiday_date" in hc_cols else hc_cols[0]
                hc_sql = f"SELECT {', '.join(hc_cols)} FROM holiday_calendar ORDER BY {hc_order}"
                holiday_calendar = list(q_all_dicts(cur, hc_sql))
                dump_json(hc_path, holiday_calendar)
                manifest["items"].append({
                    "path": str(hc_path),
                    "rows": len(holiday_calendar),
                    "checksum": sha256_file(hc_path),
                    "format": "json",
                    "table": "holiday_calendar",
                })

            # ---------- leave (NDJSON) ----------
            leave_dir = OUT / "leave"

            # balances
            lb_path = leave_dir / "leave_balances.ndjson.gz"
            lb_cols = existing_columns(cur, "employee_leave_balance", [
                "employee_id", "leave_type_id", "balance", "as_of"
            ])
            if lb_cols:
                lb_sql = f"SELECT {', '.join(lb_cols)} FROM employee_leave_balance ORDER BY employee_id, leave_type_id"
                lb_count = dump_ndjson_gz(lb_path, q_all_dicts(cur, lb_sql))
                manifest["items"].append({
                    "path": str(lb_path),
                    "rows": lb_count,
                    "checksum": sha256_file(lb_path),
                    "format": "ndjson.gz",
                    "table": "employee_leave_balance",
                })

            # requests
            lr_path = leave_dir / "leave_requests.ndjson.gz"
            lr_cols = existing_columns(cur, "leave_request", [
                "leave_request_id", "employee_id", "leave_type_id", "start_date", "end_date", "status"
            ])
            if lr_cols:
                lr_sql = f"SELECT {', '.join(lr_cols)} FROM leave_request ORDER BY leave_request_id"
                lr_count = dump_ndjson_gz(lr_path, q_all_dicts(cur, lr_sql))
                manifest["items"].append({
                    "path": str(lr_path),
                    "rows": lr_count,
                    "checksum": sha256_file(lr_path),
                    "format": "ndjson.gz",
                    "table": "leave_request",
                })

            # ---------- performance ----------
            perf_dir = OUT / "performance"

            # objectives
            obj_path = perf_dir / "objectives.ndjson.gz"
            obj_sql = """
                SELECT objective_id, employee_id, objective_text, due_date, status
                FROM objective
                ORDER BY objective_id
            """
            obj_count = dump_ndjson_gz(obj_path, q_all_dicts(cur, obj_sql))

            # reviews (manager + self in one feed) — using your real PK column names
            rev_path = perf_dir / "reviews.ndjson.gz"
            rev_sql = """
                SELECT 'manager' AS kind, mr.manager_review_id AS review_id, o.employee_id,
                       mr.manager_rating AS rating, mr.comments, mr.review_date AS reviewed_on
                FROM managerreview mr
                JOIN objective o ON o.objective_id = mr.objective_id
                UNION ALL
                SELECT 'self' AS kind, sa.self_assessment_id AS review_id, o.employee_id,
                       sa.self_rating AS rating, sa.comments, sa.submission_date AS reviewed_on
                FROM selfassessment sa
                JOIN objective o ON o.objective_id = sa.objective_id
                ORDER BY reviewed_on
            """
            rev_count = dump_ndjson_gz(rev_path, q_all_dicts(cur, rev_sql))

            # ai_perf_feedback (if present)
            aipf_path = perf_dir / "ai_perf_feedback.ndjson.gz"
            aipf_cols = existing_columns(cur, "ai_perf_feedback", [
                "id", "employee_id", "period_start", "period_end",
                "summary", "strengths", "gaps", "recommendations",
                "risk_level", "created_at"
            ])
            if aipf_cols:
                aipf_sql = f"SELECT {', '.join(aipf_cols)} FROM ai_perf_feedback ORDER BY id"
                aipf_count = dump_ndjson_gz(aipf_path, q_all_dicts(cur, aipf_sql))
                manifest["items"].append({
                    "path": str(aipf_path),
                    "rows": aipf_count,
                    "checksum": sha256_file(aipf_path),
                    "format": "ndjson.gz",
                    "table": "ai_perf_feedback",
                })

            # add perf items to manifest (objectives + reviews)
            for pth, cnt, tbl in [
                (obj_path, obj_count, "objective"),
                (rev_path, rev_count, "managerreview/selfassessment"),
            ]:
                manifest["items"].append({
                    "path": str(pth),
                    "rows": cnt,
                    "checksum": sha256_file(pth),
                    "format": "ndjson.gz",
                    "table": tbl,
                })

            # ---------- recruitment ----------
            rec_dir = OUT / "recruitment"

            # job_openings — your columns (opened_at/closed_at/headcount/status)
            jo_path = rec_dir / "job_openings.json"
            jo_sql = """
                SELECT opening_id, job_id, department_id, opened_at, closed_at, headcount, status
                FROM job_opening
                ORDER BY opening_id
            """
            openings = list(q_all_dicts(cur, jo_sql))
            dump_json(jo_path, openings)
            manifest["items"].append({
                "path": str(jo_path),
                "rows": len(openings),
                "checksum": sha256_file(jo_path),
                "format": "json",
                "table": "job_opening",
            })

            # applications — your columns (opening_id, applied_at, etc.)
            app_path = rec_dir / "applications.ndjson.gz"
            app_sql = """
                SELECT application_id, opening_id, candidate_name, candidate_email, source, applied_at
                FROM application
                ORDER BY application_id
            """
            app_count = dump_ndjson_gz(app_path, q_all_dicts(cur, app_sql))
            manifest["items"].append({
                "path": str(app_path),
                "rows": app_count,
                "checksum": sha256_file(app_path),
                "format": "ndjson.gz",
                "table": "application",
            })

            # ai_candidate_score — select only the columns that exist
            aics_path = rec_dir / "ai_candidate_score.ndjson.gz"
            aics_cols = existing_columns(cur, "ai_candidate_score", [
                "id", "opening_id", "application_id", "job_id",
                "match_score", "strengths", "gaps", "keywords", "created_at"
            ])
            if aics_cols:
                aics_sql = f"SELECT {', '.join(aics_cols)} FROM ai_candidate_score ORDER BY id"
                aics_count = dump_ndjson_gz(aics_path, q_all_dicts(cur, aics_sql))
                manifest["items"].append({
                    "path": str(aics_path),
                    "rows": aics_count,
                    "checksum": sha256_file(aics_path),
                    "format": "ndjson.gz",
                    "table": "ai_candidate_score",
                })

                        # ---------- compliance ----------
            comp_dir = OUT / "compliance"

            # certification — your actual columns
            cert_path = comp_dir / "certifications.ndjson.gz"
            cert_sql = """
                SELECT
                  cert_id,
                  employee_id,
                  name          AS certification_name,
                  issuer,
                  license_no,
                  issued_at     AS issued_date,
                  expires_at    AS expiry_date,
                  status,
                  created_at,
                  updated_at
                FROM certification
                ORDER BY cert_id
            """
            cert_count = dump_ndjson_gz(cert_path, q_all_dicts(cur, cert_sql))
            manifest["items"].append({
                "path": str(cert_path),
                "rows": cert_count,
                "checksum": sha256_file(cert_path),
                "format": "ndjson.gz",
                "table": "certification",
            })

            # work_authorization — match your columns
            wa_path = comp_dir / "work_authorizations.ndjson.gz"
            wa_sql = """
                SELECT
                  wa_id         AS work_auth_id,
                  employee_id,
                  document_type,
                  document_number,
                  country,
                  issued_at     AS start_date,
                  expires_at    AS end_date,
                  status,
                  created_at,
                  updated_at
                FROM work_authorization
                ORDER BY wa_id
            """
            wa_count = dump_ndjson_gz(wa_path, q_all_dicts(cur, wa_sql))
            manifest["items"].append({
                "path": str(wa_path),
                "rows": wa_count,
                "checksum": sha256_file(wa_path),
                "format": "ndjson.gz",
                "table": "work_authorization",
            })

    # write manifest last
    man_path = OUT / "manifest.json"
    with open(man_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, default=_json_default)
    print(f"Wrote manifest with {len(manifest['items'])} items to {man_path}")

    # ---- NEW: also regenerate AI config manifest ----
    try:
        import sys, subprocess
        ai_manifest_script = ROOT / "scripts" / "generate_ai_manifest.py"
        if ai_manifest_script.exists():
            res = subprocess.run([sys.executable, str(ai_manifest_script)], check=True, capture_output=True, text=True)
            # mirror output to console
            if res.stdout:
                print(res.stdout.strip())
            if res.stderr:
                print(res.stderr.strip())
        else:
            print(f"AI manifest script not found at {ai_manifest_script}; skipping.")
    except Exception as e:
        print(f"WARNING: Failed to generate AI manifest: {e}")

if __name__ == "__main__":
    main()
