import React, { useState } from "react";
import { createHRCase } from "../../../query/hrCases";
import { useNavigate } from "react-router-dom";
import InlineError from "../../../components/Feedback/InlineError";
import TextField from "../../../components/Forms/TextField";
import { Button } from "../../../components/ui/button";

export default function HRCasesCreate() {
  const nav = useNavigate();
  const [form, setForm] = useState({ subject: "", description: "", employee_id: "" });
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);
  function set(k,v){ setForm(s=>({...s,[k]:v})); }

  async function submit(e){
    e.preventDefault(); setBusy(true); setErr(null);
    try{
      await createHRCase({ subject: form.subject, description: form.description, employee_id: Number(form.employee_id||0) });
      nav("/support/hr-cases");
    } catch(e){ setErr(e); } finally { setBusy(false); }
  }

  return (
    <form onSubmit={submit} className="space-y-3">
      <h1 className="text-xl font-semibold">New HR Case</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <TextField label="Subject" value={form.subject} onChange={e=>set("subject", e.target.value)} required />
      <TextField label="Description" value={form.description} onChange={e=>set("description", e.target.value)} multiline />
      <TextField label="Employee ID" value={form.employee_id} onChange={e=>set("employee_id", e.target.value)} />
      <div className="flex gap-2">
        <Button type="submit" disabled={busy}>Create</Button>
        <Button type="button" variant="secondary" onClick={()=>nav(-1)}>Cancel</Button>
      </div>
    </form>
  );
}
