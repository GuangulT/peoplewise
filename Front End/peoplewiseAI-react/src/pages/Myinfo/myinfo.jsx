// src/pages/Myinfo/myinfo.jsx
import React, { useEffect, useState } from "react";
import { useEmployee } from "../../layout/myinfoLayout.jsx";
import { listAddresses } from "../../query/employeeAddresses.js";
import { listEmergencyContacts } from "../../query/employeeContacts.js";
import { listBankAccounts } from "../../query/employeeBank.js";
import AddressForm from "./forms/AddressForm";
import BankAccountForm from "./forms/BankAccountForm";
import EmergencyContactForm from "./forms/EmergencyContactForm";
import { listEmployeeDocuments } from "../../query/documents.js";

const safeArray = (x) => {
    if (Array.isArray(x)) return x;
    if (Array.isArray(x?.data)) return x.data;
    if (Array.isArray(x?.data?.data)) return x.data.data;
    if (Array.isArray(x?.items)) return x.items;
    if (Array.isArray(x?.data?.items)) return x.data.items;
    return [];
};

export default function MyInfoPage() {
    const { employeeId, employee } = useEmployee();
    const [addresses, setAddresses] = useState([]);
    const [contacts, setContacts] = useState([]);
    const [banks, setBanks] = useState([]);
    const [docs, setDocs] = useState([]);
    const [err, setErr] = useState(null);
    const [openAddress, setOpenAddress] = useState(null);
    const [openBank, setOpenBank] = useState(null);
    const [openContact, setOpenContact] = useState(null);

    async function refetchAll() {
        if (!employeeId) return;
        setErr(null);
        try {
            const [a, c, b, d] = await Promise.all([
                listAddresses(employeeId),
                listEmergencyContacts(employeeId),
                listBankAccounts(employeeId),
                listEmployeeDocuments(employeeId),
            ]);
            setAddresses(safeArray(a));
            setContacts(safeArray(c));
            setBanks(safeArray(b));
            setDocs(safeArray(d));
        } catch (e) {
            setErr(e);
        }
    }

    useEffect(() => {
        let on = true;
        if (!employeeId) return;
        (async () => {
            if (!on) return;
            await refetchAll();
        })();
        return () => { on = false; };
    }, [employeeId]);

    return (
        <section className="space-y-6">
            <h2 className="text-xl font-semibold">Profile Overview</h2>
            {err && <p className="text-red-600">Error: {String(err.message || err)}</p>}

            <Tile title="Identity">
                <KV label="Name" value={employee?.full_name || "—"} />
                <KV label="Role" value={employee?.role || "—"} />
                <KV label="Department" value={employee?.dept || "—"} />
                <KV label="Manager" value={employee?.manager || "—"} />
                <KV label="Location" value={employee?.locationTxt || "—"} />
                <KV label="Hire Date" value={employee?.hireDate || "—"} />
                <KV label="Status" value={employee?.status || "—"} />
                <KV label="Work Email" value={employee?.email || "—"} />
                <KV label="Phone" value={employee?.phone || "—"} />
            </Tile>

            <Tile title={`Addresses (${addresses.length})`}>
                <div className="space-y-2">
                    <div className="flex justify-end">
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
                                    {[a.line1, a.line2, a.city, a.state, a.postal_code, a.country]
                                        .filter(Boolean)
                                        .join(", ")} {" "}
                                    {a.is_primary ? <em className="text-slate-500">(primary)</em> : null}
                                    <div className="inline-block ml-2">
                                        <button onClick={() => setOpenAddress(a)} className="text-sm text-slate-600 underline">Edit</button>
                                    </div>
                                </li>
                            ))}
                        </ul>
                    )}
                </div>
            </Tile>

            <Tile title={`Emergency Contacts (${contacts.length})`}>
                <div className="space-y-2">
                    <div className="flex justify-end">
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
                                    {c.full_name || c.name} — {c.relationship || c.relation || "—"} — {c.phone_primary || c.phone || c.email || "—"} {" "}
                                    {c.is_primary ? <em className="text-slate-500">(primary)</em> : null}
                                    <div className="inline-block ml-2">
                                        <button onClick={() => setOpenContact(c)} className="text-sm text-slate-600 underline">Edit</button>
                                    </div>
                                </li>
                            ))}
                        </ul>
                    )}
                </div>
            </Tile>

            <Tile title={`Bank Accounts (${banks.length})`}>
                <div className="space-y-2">
                    <div className="flex justify-end">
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
                                    <div className="inline-block ml-2">
                                        <button onClick={() => setOpenBank(b)} className="text-sm text-slate-600 underline">Edit</button>
                                    </div>
                                </li>
                            ))}
                        </ul>
                    )}
                </div>
            </Tile>

            <Tile title={`Documents (${docs.length})`}>
                {docs.length === 0 ? (
                    <Empty label="No documents" />
                ) : (
                    <ul className="list-disc pl-5 space-y-1">
                        {docs.map((d) => (
                            <li key={d.document_id || d.id}>{d.filename || d.name || "Document"}</li>
                        ))}
                    </ul>
                )}
            </Tile>
        </section>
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
function KV({ label, value }) {
    return (
        <div className="grid grid-cols-3 gap-3 text-sm">
            <div className="text-slate-500">{label}</div>
            <div className="col-span-2 break-words">
                {typeof value === "object" ? JSON.stringify(value) : value}
            </div>
        </div>
    );
}
function Empty({ label = "Empty" }) {
    return <p className="text-slate-500 text-sm">{label}</p>;
}
