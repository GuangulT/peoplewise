import React, { useEffect, useState } from "react";
import { listLeaveRequests, approveLeaveRequest, rejectLeaveRequest } from "../../../query/leave";
import LeaveRequestsTable from "../../../components/Table/LeaveRequestsTable";
import InlineError from "../../../components/Feedback/InlineError";
import { Button } from "../../../components/ui/button";
import { useConfirm } from "../../../components/Feedback/useConfirm";

export default function LeaveRequests() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);
  const confirm = useConfirm();

  async function load() {
    setLoading(true); setErr(null);
    try{
      const data = await listLeaveRequests();
      const items = (data?.data ?? data ?? []).map(r=>({
        id: r.leave_request_id ?? r.id,
        employee_name: r.employee_name || r.employee || r.employee_id,
        leave_type: r.leave_type_name || r.leave_type || r.leave_type_id,
        date_range: `${r.start_date} → ${r.end_date}`,
        status: r.status
      }));
      setRows(items);
    } catch(e){ setErr(e); } finally { setLoading(false); }
  }

  useEffect(()=>{ load(); }, []);

  async function doApprove(id){
    const ok = await confirm({ title: "Approve request?", description: "Confirm approval." });
    if (!ok) return;
    await approveLeaveRequest(id);
    load();
  }

  async function doReject(id){
    const ok = await confirm({ title: "Reject request?", description: "Confirm rejection." });
    if (!ok) return;
    await rejectLeaveRequest(id);
    load();
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-xl font-semibold">Leave Requests</h1>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={load}>Refresh</Button>
        </div>
      </div>
      {err && <InlineError>{String(err.message || err)}</InlineError>}
      <LeaveRequestsTable
        rows={rows}
        loading={loading}
        onRowClick={(r)=>{}}
      />
      <div className="mt-3 flex gap-2 text-sm">
        <span>Actions:</span>
        <Button size="sm" onClick={()=>rows[0]?.id && doApprove(rows[0].id)}>Approve first</Button>
        <Button size="sm" variant="destructive" onClick={()=>rows[0]?.id && doReject(rows[0].id)}>Reject first</Button>
      </div>
    </div>
  );
}
