import React, { useState, useEffect } from "react";
import { createAddress, updateAddress, makePrimaryAddress } from "../../../query/employeeAddresses";

export default function AddressForm({ employeeId, initial = null, onSaved = () => {}, onCancel = () => {} }) {
    const [form, setForm] = useState({
        type: "home",
        line1: "",
        line2: "",
        city: "",
        state: "",
        postal_code: "",
        country: "",
        is_primary: false,
        valid_from: "",
        valid_to: "",
    });
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        if (initial) setForm({ ...form, ...initial });
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [initial]);

    async function submit(e) {
        e.preventDefault();
        setSaving(true);
        try {
            if (initial?.address_id) {
                await updateAddress(employeeId, initial.address_id, form);
            } else {
                await createAddress(employeeId, form);
            }
            if (form.is_primary && initial?.address_id) {
                await makePrimaryAddress(employeeId, initial.address_id);
            }
            onSaved();
        } catch (err) {
            console.error(err);
            alert("Failed to save address");
        } finally {
            setSaving(false);
        }
    }

    return (
        <form onSubmit={submit} className="grid gap-2">
            <div className="grid grid-cols-2 gap-2">
                <input value={form.line1} onChange={(e)=>setForm(f=>({...f,line1:e.target.value}))} placeholder="Address line 1" className="rounded border p-2" />
                <input value={form.line2} onChange={(e)=>setForm(f=>({...f,line2:e.target.value}))} placeholder="Address line 2" className="rounded border p-2" />
            </div>
            <div className="grid grid-cols-3 gap-2">
                <input value={form.city} onChange={(e)=>setForm(f=>({...f,city:e.target.value}))} placeholder="City" className="rounded border p-2" />
                <input value={form.state} onChange={(e)=>setForm(f=>({...f,state:e.target.value}))} placeholder="State" className="rounded border p-2" />
                <input value={form.postal_code} onChange={(e)=>setForm(f=>({...f,postal_code:e.target.value}))} placeholder="Postal code" className="rounded border p-2" />
            </div>
            <div className="grid grid-cols-2 gap-2">
                <input value={form.country} onChange={(e)=>setForm(f=>({...f,country:e.target.value}))} placeholder="Country (US)" className="rounded border p-2" />
                <label className="flex items-center gap-2"><input type="checkbox" checked={form.is_primary} onChange={(e)=>setForm(f=>({...f,is_primary:e.target.checked}))} /> Primary</label>
            </div>
            <div className="flex gap-2">
                <button disabled={saving} className="rounded bg-emerald-600 text-white px-3 py-1">{saving?"Saving…":"Save"}</button>
                <button type="button" onClick={onCancel} className="rounded border px-3 py-1">Cancel</button>
            </div>
        </form>
    );
}
