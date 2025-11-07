import React, { useEffect, useState } from "react";
import { getHRCase, updateHRCase } from "../../../query/hrCases";
import { useParams, useNavigate } from "react-router-dom";
import InlineError from "../../../components/Feedback/InlineError";
import TextField from "../../../components/Forms/TextField";
import { Button } from "../../../components/ui/button";

export default function HRCasesDetail() {
  const { id } = useParams();
  const nav = useNavigate();
  const [form, setForm] = useState({ subject: "", description: "", status: "" });
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);
  function set(k,v){ setForm(s=>({...s,[k]:v})); }

  useEffect(()=>{
    (async ()=>{
      try {
        const data = await getHRCase(id);
        const p = data?.data ?? data;
        setForm({ subject: p.subject||"", description: p.description||"", status: p.status||"" });
      } catch(e){ setErr(e); }
    })();
  }, [id]);

  async function save(e){
    e.preventDefault(); setBusy(true); setErr(null);
    try {
      await updateHRCase(id, form);
      nav("/support/hr-cases");
    } catch(e){ setErr(e); } finally { setBusy(false); }
  }

  return (
    <form onSubmit={save} className="space-y-3">
      <h1 className="text-xl font-semibold">HR Case #{id}</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <TextField label="Subject" value={form.subject} onChange={e=>set("subject", e.target.value)} />
      <TextField label="Description" value={form.description} onChange={e=>set("description", e.target.value)} multiline />
      <TextField label="Status" value={form.status} onChange={e=>set("status", e.target.value)} />
      <div className="flex gap-2">
        <Button type="submit" disabled={busy}>Save</Button>
        <Button type="button" variant="secondary" onClick={()=>nav(-1)}>Back</Button>
      </div>
    </form>
  );
}
