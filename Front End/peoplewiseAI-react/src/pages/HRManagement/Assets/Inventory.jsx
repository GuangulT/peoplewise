import React, { useEffect, useState } from "react";
import { listAssets, createAsset, assignAsset, returnAssignment } from "../../../query/assets";
import AssetsTable from "../../../components/Table/AssetsTable";
import InlineError from "../../../components/Feedback/InlineError";
import { Button } from "../../../components/ui/button";
import TextField from "../../../components/Forms/TextField";
import { useConfirm } from "../../../components/Feedback/useConfirm";

export default function Inventory() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);

  const [newAsset, setNewAsset] = useState({ asset_tag: "", type: "", model: "" });
  const [assign, setAssign] = useState({ asset_id: "", employee_id: "" });
  const [returnId, setReturnId] = useState("");
  const confirm = useConfirm();

  async function load() {
    setLoading(true); setErr(null);
    try {
      const data = await listAssets();
      const items = (data?.data ?? data ?? []).map(a => ({
        id: a.asset_id ?? a.id,
        asset_tag: a.asset_tag,
        type: a.type,
        model: a.model,
        status: a.status
      }));
      setRows(items);
    } catch (e) { setErr(e); } finally { setLoading(false); }
  }

  useEffect(() => { load(); }, []);

  async function onCreate(e) {
    e.preventDefault();
    await createAsset(newAsset);
    setNewAsset({ asset_tag: "", type: "", model: "" });
    load();
  }

  async function onAssign(e) {
    e.preventDefault();
    await assignAsset({ asset_id: Number(assign.asset_id), employee_id: Number(assign.employee_id) });
    setAssign({ asset_id: "", employee_id: "" });
    load();
  }

  async function onReturn(e) {
    e.preventDefault();
    const ok = await confirm({ title: "Return assignment?", description: "Confirm asset return." });
    if (!ok) return;
    await returnAssignment(Number(returnId));
    setReturnId("");
    load();
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold">Assets Inventory</h1>
        {err && <InlineError>{String(err.message || err)}</InlineError>}
        <AssetsTable rows={rows} loading={loading} />
      </div>

      <form onSubmit={onCreate} className="space-y-2">
        <h2 className="font-medium">Create Asset</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-2">
          <TextField label="Asset Tag" value={newAsset.asset_tag} onChange={e=>setNewAsset(s=>({...s, asset_tag:e.target.value}))} required />
          <TextField label="Type" value={newAsset.type} onChange={e=>setNewAsset(s=>({...s, type:e.target.value}))} required />
          <TextField label="Model" value={newAsset.model} onChange={e=>setNewAsset(s=>({...s, model:e.target.value}))} />
          <div className="flex items-end"><Button type="submit">Create</Button></div>
        </div>
      </form>

      <form onSubmit={onAssign} className="space-y-2">
        <h2 className="font-medium">Assign Asset</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
          <TextField label="Asset ID" value={assign.asset_id} onChange={e=>setAssign(s=>({...s, asset_id:e.target.value}))} required />
          <TextField label="Employee ID" value={assign.employee_id} onChange={e=>setAssign(s=>({...s, employee_id:e.target.value}))} required />
          <div className="flex items-end"><Button type="submit">Assign</Button></div>
        </div>
      </form>

      <form onSubmit={onReturn} className="space-y-2">
        <h2 className="font-medium">Return Assignment</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
          <TextField label="Assignment ID" value={returnId} onChange={e=>setReturnId(e.target.value)} required />
          <div className="md:col-span-2 flex items-end"><Button type="submit" variant="secondary">Return</Button></div>
        </div>
      </form>
    </div>
  );
}
