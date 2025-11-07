import React, { useState } from "react";
import { rankCandidatesForOpening } from "../../query/ai"; // expects POST to /api/v1/ai/resume/screen-opening/{opening_id}
import InlineError from "../../components/Feedback/InlineError";
import { Button } from "../../components/ui/button";
import DataTable from "../../components/Table/DataTable";

export default function CandidateRanking() {
  const [openingId, setOpeningId] = useState("");
  const [rows, setRows] = useState([]);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function run() {
    setBusy(true); setErr(null);
    try {
      const data = await rankCandidatesForOpening(openingId);
      const list = data?.data ?? data ?? [];
      setRows(list.map(x => ({
        name: x.name,
        email: x.email,
        match: x.match_score ?? x.score,
        notes: x.notes ?? ""
      })));
    } catch (e) { setErr(e); } finally { setBusy(false); }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">AI Candidate Ranking</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <div className="flex gap-2">
        <input className="border rounded px-3 py-2" placeholder="Opening ID" value={openingId} onChange={e=>setOpeningId(e.target.value)} />
        <Button onClick={run} disabled={!openingId || busy}>Run</Button>
      </div>
      <DataTable
        columns={[
          { header: "Name", accessorKey: "name" },
          { header: "Email", accessorKey: "email" },
          { header: "Match", accessorKey: "match" },
          { header: "Notes", accessorKey: "notes" }
        ]}
        data={rows}
        loading={busy}
      />
    </div>
  );
}
