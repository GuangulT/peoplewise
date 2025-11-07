import React, { useState, useEffect } from "react";
import { createBankAccount, updateBankAccount, makePrimaryBankAccount } from "../../../query/employeeBank";

export default function BankAccountForm({ employeeId, initial = null, onSaved = () => {}, onCancel = () => {} }) {
    const [form, setForm] = useState({
        account_type: "checking",
        bank_name: "",
        account_number_last4: "",
        routing_number: "",
        iban: "",
        swift_bic: "",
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
            if (initial?.bank_account_id) {
                await updateBankAccount(employeeId, initial.bank_account_id, form);
                if (form.is_primary) await makePrimaryBankAccount(employeeId, initial.bank_account_id);
            } else {
                await createBankAccount(employeeId, form);
            }
            onSaved();
        } catch (err) {
            console.error(err);
            alert("Failed to save bank account");
        } finally {
            setSaving(false);
        }
    }

    return (
        <form onSubmit={submit} className="grid gap-2">
            <input value={form.bank_name} onChange={(e)=>setForm(f=>({...f,bank_name:e.target.value}))} placeholder="Bank name" className="rounded border p-2" />
            <div className="grid grid-cols-2 gap-2">
                <input value={form.account_number_last4} onChange={(e)=>setForm(f=>({...f,account_number_last4:e.target.value}))} placeholder="Last 4" className="rounded border p-2" />
                <input value={form.routing_number} onChange={(e)=>setForm(f=>({...f,routing_number:e.target.value}))} placeholder="Routing number" className="rounded border p-2" />
            </div>
            <div className="grid grid-cols-2 gap-2">
                <input value={form.iban} onChange={(e)=>setForm(f=>({...f,iban:e.target.value}))} placeholder="IBAN" className="rounded border p-2" />
                <input value={form.swift_bic} onChange={(e)=>setForm(f=>({...f,swift_bic:e.target.value}))} placeholder="SWIFT/BIC" className="rounded border p-2" />
            </div>
            <label className="flex items-center gap-2"><input type="checkbox" checked={form.is_primary} onChange={(e)=>setForm(f=>({...f,is_primary:e.target.checked}))} /> Set primary</label>
            <div className="flex gap-2">
                <button disabled={saving} className="rounded bg-emerald-600 text-white px-3 py-1">{saving?"Saving…":"Save"}</button>
                <button type="button" onClick={onCancel} className="rounded border px-3 py-1">Cancel</button>
            </div>
        </form>
    );
}
