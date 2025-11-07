import React, { useEffect, useState } from "react";
import { listHRCases } from "../../../query/hrCases";
import HRCasesTable from "../../../components/Table/HRCasesTable";
import InlineError from "../../../components/Feedback/InlineError";
import { Button } from "../../../components/ui/button";
import { useNavigate } from "react-router-dom";
import EmptyState from "../../../components/Feedback/EmptyState";

export default function HRCasesList() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);
  const nav = useNavigate();

  useEffect(() => {
    (async () => {
      setLoading(true); setErr(null);
      try {
        const data = await listHRCases();
        const items = (data?.data ?? data ?? []).map(c => ({
          id: c.case_id ?? c.id,
          case_id: c.case_id ?? c.id,
          subject: c.subject || c.title,
          status: c.status,
          created_at: c.created_at
        }));
        setRows(items);
      } catch (e) { setErr(e); } finally { setLoading(false); }
    })();
  }, []);

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-xl font-semibold">HR Cases</h1>
        <Button onClick={()=>nav("/support/hr-cases/create")}>New Case</Button>
      </div>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      {!loading && rows.length===0 ? (
        <EmptyState title="No cases">
          <Button onClick={()=>nav("/support/hr-cases/create")}>Create Case</Button>
        </EmptyState>
      ) : (
        <HRCasesTable rows={rows} loading={loading} onRowClick={(r)=>nav(`/support/hr-cases/${r.id}`)} />
      )}
    </div>
  );
}
