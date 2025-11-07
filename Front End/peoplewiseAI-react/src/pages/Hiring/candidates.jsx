import React, { useEffect, useState } from "react";
import { listCandidates } from "../../query/jobs"; // assuming same module exposes candidates; adjust if separate
import CandidatesTable from "../../components/Table/CandidatesTable";
import InlineError from "../../components/Feedback/InlineError";

export default function Candidates() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);

  useEffect(() => {
    (async () => {
      setLoading(true); setErr(null);
      try {
        const data = await listCandidates();
        const items = (data?.data ?? data ?? []).map(c => ({
          id: c.candidate_id ?? c.id,
          name: c.name || [c.first_name, c.last_name].filter(Boolean).join(" "),
          email: c.email,
          ai_score: c.ai_score ?? c.score
        }));
        setRows(items);
      } catch (e) { setErr(e); } finally { setLoading(false); }
    })();
  }, []);

  return (
    <div>
      <h1 className="text-xl font-semibold mb-3">Candidates</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <CandidatesTable rows={rows} loading={loading} />
    </div>
  );
}
