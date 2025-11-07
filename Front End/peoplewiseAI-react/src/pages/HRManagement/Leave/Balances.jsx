import React, { useState } from "react";
import { getBalances, accrue } from "../../../query/leaveBalances";
import LeaveBalancesTable from "../../../components/Table/LeaveBalancesTable";
import InlineError from "../../../components/Feedback/InlineError";
import { Button } from "../../../components/ui/button";
import TextField from "../../../components/Forms/TextField";

export default function Balances() {
  const [employeeId, setEmployeeId] = useState("");
  const [rows, setRows] = useState([]);
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);

  async function load() {
    setBusy(true); setErr(null);
    try{
      const data = await getBalances(employeeId);
      const items = (data?.data ?? data ?? []).map(b => ({
        leave_type: b.leave_type_name || b.leave_type || b.leave_type_id,
        balance_days: b.balance_days,
        ytd_taken: b.ytd_taken
      }));
      setRows(items);
    } catch(e){ setErr(e); } finally { setBusy(false); }
  }

  async function doAccrue(leaveTypeId) {
    await accrue(employeeId, leaveTypeId);
    load();
  }

  return (
    <div className="space-y-3">
      <h1 className="text-xl font-semibold">Leave Balances</h1>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <div className="flex gap-2">
        <TextField label="Employee ID" value={employeeId} onChange={e=>setEmployeeId(e.target.value)} />
        <Button onClick={load} disabled={!employeeId || busy}>Load</Button>
      </div>
      <LeaveBalancesTable rows={rows} loading={busy} />
      <div className="text-sm text-slate-500">Tip: Call accrue with a specific leaveTypeId (wire a button per row if desired).</div>
    </div>
  );
}
