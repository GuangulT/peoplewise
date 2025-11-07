// src/pages/Myinfo/UpdateInfo.jsx
import React, { useEffect, useState } from "react";
import { useEmployee } from "../../layout/myinfoLayout.jsx";
import { updateMe } from "../../query/users.js";
import { updateEmployee } from "../../query/employees.js";
import { listAddresses } from "../../query/employeeAddresses";
import { listEmergencyContacts } from "../../query/employeeContacts";
import { listBankAccounts } from "../../query/employeeBank";
import AddressForm from "./forms/AddressForm";
import BankAccountForm from "./forms/BankAccountForm";
import EmergencyContactForm from "./forms/EmergencyContactForm";

export default function MyInfoUpdate() {
    const { employee, employeeId } = useEmployee();
    const [form, setForm] = useState({ phone: "", personal_email: "" });
    const [saving, setSaving] = useState(false);
    const [msg, setMsg] = useState("");
    const [err, setErr] = useState(null);
    const [addresses, setAddresses] = useState([]);
    const [contacts, setContacts] = useState([]);
    const [banks, setBanks] = useState([]);
    const [openAddress, setOpenAddress] = useState(null);
    const [openContact, setOpenContact] = useState(null);
    const [openBank, setOpenBank] = useState(null);

    useEffect(() => {
        setForm({ phone: employee?.phone || "", personal_email: employee?.personal_email || "" });
    }, [employee]);

    async function refetchAll() {
        if (!employeeId) return;
        try {
            const [a, c, b] = await Promise.all([
                listAddresses(employeeId),
                listEmergencyContacts(employeeId),
                listBankAccounts(employeeId),
            ]);
            const safeArray = (x) => {
                if (Array.isArray(x)) return x;
                if (Array.isArray(x?.data)) return x.data;
                if (Array.isArray(x?.data?.data)) return x.data.data;
                if (Array.isArray(x?.items)) return x.items;
                if (Array.isArray(x?.data?.items)) return x.data.items;
                return [];
            };
            setAddresses(safeArray(a));
            setContacts(safeArray(c));
            setBanks(safeArray(b));
        } catch (e) {
            console.warn("Failed to refresh lists", e);
        }
    }

    useEffect(() => { refetchAll(); }, [employeeId]);

    async function onSubmit(e) {
        e.preventDefault();
        setSaving(true);
        setMsg("");
        setErr(null);
        try {
            // Update phone and personal_email (personal_email backend support may vary)
            const patch = { phone: form.phone };
            if (form.personal_email) patch.personal_email = form.personal_email;
            await updateEmployee(employeeId, patch);
            setMsg("Saved!");
        } catch (e1) {
            setErr(e1);
        } finally {
            setSaving(false);
        }
    }

    return (
        <section className="space-y-4">
            <h2 className="text-xl font-semibold">Update Contact Info</h2>
            <p className="text-sm text-slate-500">Only non-sensitive contact fields can be edited here. For other profile changes contact HR.</p>
            {err && <p className="text-red-600">Error: {String(err.message || err)}</p>}
            {msg && <p className="text-emerald-700">{msg}</p>}

            <div className="grid gap-4 max-w-xl">
                <KV label="Name" value={employee?.full_name || "—"} />
                <KV label="SSN" value={employee?.ssn ? "•••-••-" + String(employee.ssn).slice(-4) : "—"} />
                <KV label="Work email" value={employee?.email || "—"} />

                <form onSubmit={onSubmit} className="grid gap-4">
                    <L label="Personal email">
                        <input
                            type="email"
                            className="rounded border px-3 py-2 w-full"
                            value={form.personal_email}
                            onChange={(e) => setForm((f) => ({ ...f, personal_email: e.target.value }))}
                        />
                    </L>
                    <L label="Phone">
                        <input
                            className="rounded border px-3 py-2 w-full"
                            value={form.phone}
                            onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))}
                        />
                    </L>
                    <div className="flex gap-2">
                        <button
                            disabled={saving}
                            className="self-start rounded bg-emerald-600 text-white px-4 py-2 hover:bg-emerald-700 disabled:opacity-60"
                        >
                            {saving ? "Saving…" : "Save"}
                        </button>
                        <button type="button" onClick={refetchAll} className="rounded border px-4 py-2">Refresh lists</button>
                    </div>
                </form>

                <div className="mt-4 space-y-4">
                    <Tile title={`Addresses (${addresses.length})`}>
                        <div className="flex justify-end mb-2">
                            <button onClick={() => setOpenAddress({})} className="rounded border px-2 py-1 text-sm">Add address</button>
                        </div>
                        {openAddress ? (
                            <AddressForm
                                employeeId={employeeId}
                                initial={openAddress}
                                onSaved={() => { setOpenAddress(null); refetchAll(); }}
                                onCancel={() => setOpenAddress(null)}
                            />
                        ) : null}
                        {addresses.length === 0 ? (
                            <Empty label="No addresses" />
                        ) : (
                            <ul className="list-disc pl-5 space-y-1">
                                {addresses.map((a) => (
                                    <li key={a.address_id || `${a.line1}-${a.city}`}>
                                        {[a.line1, a.line2, a.city, a.state, a.postal_code, a.country].filter(Boolean).join(", ")} {a.is_primary ? <em className="text-slate-500">(primary)</em> : null}
                                        <button onClick={() => setOpenAddress(a)} className="ml-2 text-sm text-slate-600 underline">Edit</button>
                                    </li>
                                ))}
                            </ul>
                        )}
                    </Tile>

                    <Tile title={`Emergency Contacts (${contacts.length})`}>
                        <div className="flex justify-end mb-2">
                            <button onClick={() => setOpenContact({})} className="rounded border px-2 py-1 text-sm">Add contact</button>
                        </div>
                        {openContact ? (
                            <EmergencyContactForm
                                employeeId={employeeId}
                                initial={openContact}
                                onSaved={() => { setOpenContact(null); refetchAll(); }}
                                onCancel={() => setOpenContact(null)}
                            />
                        ) : null}
                        {contacts.length === 0 ? (
                            <Empty label="No emergency contacts" />
                        ) : (
                            <ul className="list-disc pl-5 space-y-1">
                                {contacts.map((c) => (
                                    <li key={c.contact_id || `${c.name}-${c.phone}`}>
                                        {c.full_name || c.name} — {c.relationship || c.relation || "—"} — {c.phone_primary || c.phone || c.email || "—"} {c.is_primary ? <em className="text-slate-500">(primary)</em> : null}
                                        <button onClick={() => setOpenContact(c)} className="ml-2 text-sm text-slate-600 underline">Edit</button>
                                    </li>
                                ))}
                            </ul>
                        )}
                    </Tile>

                    <Tile title={`Bank Accounts (${banks.length})`}>
                        <div className="flex justify-end mb-2">
                            <button onClick={() => setOpenBank({})} className="rounded border px-2 py-1 text-sm">Add bank</button>
                        </div>
                        {openBank ? (
                            <BankAccountForm
                                employeeId={employeeId}
                                initial={openBank}
                                onSaved={() => { setOpenBank(null); refetchAll(); }}
                                onCancel={() => setOpenBank(null)}
                            />
                        ) : null}
                        {banks.length === 0 ? (
                            <Empty label="No bank accounts" />
                        ) : (
                            <ul className="list-disc pl-5 space-y-1">
                                {banks.map((b) => (
                                    <li key={b.bank_account_id || `${b.bank_name}-${b.last4}`}>
                                        {b.bank_name || "—"} — ****{b.account_number_last4 || b.last4 || "—"} {b.is_primary ? "(primary)" : ""}
                                        <button onClick={() => setOpenBank(b)} className="ml-2 text-sm text-slate-600 underline">Edit</button>
                                    </li>
                                ))}
                            </ul>
                        )}
                    </Tile>
                </div>
            </div>
        </section>
    );
}

function L({ label, children }) {
    return (
        <label className="grid gap-1">
            <span className="text-sm text-slate-600">{label}</span>
            {children}
        </label>
    );
}

function KV({ label, value }) {
    return (
        <div className="grid grid-cols-3 gap-3 text-sm">
            <div className="text-slate-500">{label}</div>
            <div className="col-span-2 break-words">{value}</div>
        </div>
    );
}

function Tile({ title, children }) {
    return (
        <div className="rounded-xl border p-4">
            <h3 className="font-medium mb-2">{title}</h3>
            {children}
        </div>
    );
}
function Empty({ label = "Empty" }) {
    return <p className="text-slate-500 text-sm">{label}</p>;
}
