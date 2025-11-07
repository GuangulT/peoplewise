import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createJob } from "../../query/jobs";
import InlineError from "../../components/Feedback/InlineError";
import { Button } from "../../components/ui/button";
import TextField from "../../components/Forms/TextField";

export default function JobCreate() {
  const nav = useNavigate();
  const [form, setForm] = useState({ title: "", department_id: "", openings: 1 });
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);

  function set(k, v) { setForm(s => ({ ...s, [k]: v })); }

  async function submit(e) {
    e.preventDefault(); setBusy(true); setErr(null);
    try {
      await createJob({ title: form.title, department_id: Number(form.department_id || 0), openings: Number(form.openings||0) });
      nav("/hiring/jobs");
    } catch (e) { setErr(e); } finally { setBusy(false); }
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <h1 className="text-xl font-semibold">Create Job</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <TextField label="Title" value={form.title} onChange={e=>set("title", e.target.value)} required />
      <TextField label="Department ID" value={form.department_id} onChange={e=>set("department_id", e.target.value)} required />
      <TextField label="Openings" type="number" value={form.openings} onChange={e=>set("openings", e.target.value)} />
      <div className="flex gap-2">
        <Button type="submit" disabled={busy}>Create</Button>
        <Button type="button" variant="secondary" onClick={()=>nav(-1)}>Cancel</Button>
      </div>
    </form>
  );
}
