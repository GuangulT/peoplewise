import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getJob, updateJob, deleteJob } from "../../query/jobs";
import InlineError from "../../components/Feedback/InlineError";
import { Button } from "../../components/ui/button";
import TextField from "../../components/Forms/TextField";
import { useConfirm } from "../../components/Feedback/useConfirm";

export default function JobEdit() {
  const { id } = useParams();
  const nav = useNavigate();
  const [form, setForm] = useState({ title: "", department_id: "", openings: 0 });
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);
  const confirm = useConfirm();

  function set(k, v) { setForm(s => ({ ...s, [k]: v })); }

  useEffect(() => {
    (async () => {
      try {
        const data = await getJob(id);
        const p = data?.data ?? data;
        setForm({
          title: p.title || p.job_title || "",
          department_id: p.department_id ?? "",
          openings: p.openings ?? p.open_positions ?? 0
        });
      } catch (e) { setErr(e); }
    })();
  }, [id]);

  async function save(e) {
    e.preventDefault(); setBusy(true); setErr(null);
    try {
      await updateJob(id, { title: form.title, department_id: Number(form.department_id||0), openings: Number(form.openings||0) });
      nav("/hiring/jobs");
    } catch (e) { setErr(e); } finally { setBusy(false); }
  }

  async function remove() {
    const ok = await confirm({ title: "Delete job?", description: "This cannot be undone." });
    if (!ok) return;
    await deleteJob(id);
    nav("/hiring/jobs");
  }

  return (
    <form onSubmit={save} className="space-y-4">
      <h1 className="text-xl font-semibold">Edit Job</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <TextField label="Title" value={form.title} onChange={e=>set("title", e.target.value)} required />
      <TextField label="Department ID" value={form.department_id} onChange={e=>set("department_id", e.target.value)} required />
      <TextField label="Openings" type="number" value={form.openings} onChange={e=>set("openings", e.target.value)} />
      <div className="flex gap-2">
        <Button type="submit" disabled={busy}>Save</Button>
        <Button type="button" variant="destructive" onClick={remove}>Delete</Button>
        <Button type="button" variant="secondary" onClick={()=>nav(-1)}>Back</Button>
      </div>
    </form>
  );
}
