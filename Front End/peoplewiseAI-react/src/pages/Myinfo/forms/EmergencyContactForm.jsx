import React, { useState, useEffect } from "react";
import { createEmergencyContact, updateEmergencyContact, makePrimaryEmergencyContact } from "../../../query/employeeContacts";

export default function EmergencyContactForm({ employeeId, initial = null, onSaved = () => {}, onCancel = () => {} }) {
    const [form, setForm] = useState({
        full_name: "",
        relation: "spouse",
        phone_primary: "",
        phone_alt: "",
        email: "",
        is_primary: false,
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
            if (initial?.contact_id) {
                await updateEmergencyContact(employeeId, initial.contact_id, form);
                if (form.is_primary) await makePrimaryEmergencyContact(employeeId, initial.contact_id);
            } else {
                await createEmergencyContact(employeeId, form);
            }
            onSaved();
        } catch (err) {
            console.error(err);
            alert("Failed to save contact");
        } finally {
            setSaving(false);
        }
    }

    return (
        <form onSubmit={submit} className="grid gap-2">
            <input value={form.full_name} onChange={(e)=>setForm(f=>({...f,full_name:e.target.value}))} placeholder="Full name" className="rounded border p-2" />
            <input value={form.relation} onChange={(e)=>setForm(f=>({...f,relation:e.target.value}))} placeholder="Relation (spouse)" className="rounded border p-2" />
            <div className="grid grid-cols-2 gap-2">
                <input value={form.phone_primary} onChange={(e)=>setForm(f=>({...f,phone_primary:e.target.value}))} placeholder="Phone" className="rounded border p-2" />
                <input value={form.email} onChange={(e)=>setForm(f=>({...f,email:e.target.value}))} placeholder="Email" className="rounded border p-2" />
            </div>
            <label className="flex items-center gap-2"><input type="checkbox" checked={form.is_primary} onChange={(e)=>setForm(f=>({...f,is_primary:e.target.checked}))} /> Primary</label>
            <div className="flex gap-2">
                <button disabled={saving} className="rounded bg-emerald-600 text-white px-3 py-1">{saving?"Saving…":"Save"}</button>
                <button type="button" onClick={onCancel} className="rounded border px-3 py-1">Cancel</button>
            </div>
        </form>
    );
}
