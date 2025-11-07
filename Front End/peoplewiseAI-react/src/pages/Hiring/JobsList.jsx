import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { listJobs, deleteJob } from "../../query/jobs";
import JobsTable from "../../components/Table/JobsTable";
import { useConfirm } from "../../components/Feedback/useConfirm";
import EmptyState from "../../components/Feedback/EmptyState";
import InlineError from "../../components/Feedback/InlineError";
import { Button } from "../../components/ui/button";

export default function JobsList() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);
  const confirm = useConfirm();
  const nav = useNavigate();

  async function load() {
    setLoading(true); setErr(null);
    try {
      const data = await listJobs();
      const items = (data?.data ?? data ?? []).map(j => ({
        id: j.job_id ?? j.id,
        title: j.title || j.job_title,
        department: j.department_name || j.department || "",
        openings: j.openings ?? j.open_positions ?? 0
      }));
      setRows(items);
    } catch (e) { setErr(e); }
    finally { setLoading(false); }
  }

  useEffect(() => { load(); }, []);

  async function onDelete(id) {
    const ok = await confirm({ title: "Delete job?", description: "This cannot be undone." });
    if (!ok) return;
    await deleteJob(id);
    load();
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <h1 className="text-xl font-semibold">Jobs</h1>
        <Button onClick={() => nav("/hiring/jobs/create")}>Create Job</Button>
      </div>

      {err && <InlineError>{String(err.message || err)}</InlineError>}
      {!loading && rows.length === 0 ? (
        <EmptyState title="No jobs" description="Create your first job.">
          <Button onClick={() => nav("/hiring/jobs/create")}>New Job</Button>
        </EmptyState>
      ) : (
        <JobsTable
          rows={rows}
          loading={loading}
          onRowClick={(r) => nav(`/hiring/jobs/${r.id}/edit`)}
        />
      )}

      <div className="mt-2 text-sm text-slate-500">Tip: Click a row to edit, or delete from the edit page.</div>
    </div>
  );
}
