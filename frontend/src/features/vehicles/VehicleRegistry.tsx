import { useCallback, useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";

import { createVehicle, listVehicles, setVehicleActive, updateVehicle, type ServiceStatus, type Vehicle, type VehicleInput, type VehicleType } from "../../api/vehicles";
import { useAuth } from "../../auth/useAuth";
import "./vehicle-registry.css";

const blank: VehicleInput = {
  vehicle_code: "", display_name: "", plate_number: "", vehicle_type: "van",
  make: null, model: null, model_year: null, passenger_capacity: null,
  service_status: "available",
};
const pageSize = 25;

function Modal({ title, children, onClose }: { title: string; children: ReactNode; onClose: () => void }) {
  const closeRef = useRef<HTMLButtonElement>(null);
  const dialogRef = useRef<HTMLElement>(null);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    closeRef.current?.focus();
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onClose();
        return;
      }
      if (event.key !== "Tab") return;
      const controls = dialogRef.current?.querySelectorAll<HTMLElement>(
        'button:not(:disabled), input:not(:disabled), select:not(:disabled)',
      );
      if (!controls?.length) return;
      const first = controls[0];
      const last = controls[controls.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      previous?.focus();
    };
  }, [onClose]);
  return <div className="vehicle-modal__backdrop" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
    <section ref={dialogRef} className="vehicle-modal" role="dialog" aria-modal="true" aria-labelledby="vehicle-modal-title">
      <header><h2 id="vehicle-modal-title">{title}</h2><button ref={closeRef} type="button" onClick={onClose} aria-label="Close dialog">×</button></header>
      {children}
    </section>
  </div>;
}

function VehicleForm({ vehicle, busy, error, onCancel, onSave }: { vehicle?: Vehicle; busy: boolean; error: string; onCancel: () => void; onSave: (value: VehicleInput) => Promise<void> }) {
  const [value, setValue] = useState<VehicleInput>(vehicle ? {
    vehicle_code: vehicle.vehicle_code, display_name: vehicle.display_name,
    plate_number: vehicle.plate_number ?? "", vehicle_type: vehicle.vehicle_type ?? "van",
    make: vehicle.make, model: vehicle.model, model_year: vehicle.model_year,
    passenger_capacity: vehicle.passenger_capacity, service_status: vehicle.service_status,
  } : blank);
  const set = (name: keyof VehicleInput, next: unknown) => setValue(current => ({ ...current, [name]: next }));
  const submit = (event: FormEvent) => {
    event.preventDefault();
    void onSave({ ...value, vehicle_code: value.vehicle_code.trim().toUpperCase(), plate_number: value.plate_number?.trim().toUpperCase() ?? "", display_name: value.display_name.trim(), make: value.make?.trim() || null, model: value.model?.trim() || null });
  };
  return <form className="vehicle-form" onSubmit={submit}>
    <label>Vehicle code<input required minLength={3} maxLength={32} value={value.vehicle_code} onChange={e => set("vehicle_code", e.target.value)} /></label>
    <label>Display name<input required maxLength={120} value={value.display_name} onChange={e => set("display_name", e.target.value)} /></label>
    <label>Plate number<input required maxLength={20} value={value.plate_number ?? ""} onChange={e => set("plate_number", e.target.value)} /></label>
    <label>Vehicle type<select value={value.vehicle_type ?? "van"} onChange={e => set("vehicle_type", e.target.value as VehicleType)}>{["sedan","suv","van","shuttle","truck","other"].map(x => <option key={x} value={x}>{x}</option>)}</select></label>
    <label>Make<input maxLength={80} value={value.make ?? ""} onChange={e => set("make", e.target.value)} /></label>
    <label>Model<input maxLength={80} value={value.model ?? ""} onChange={e => set("model", e.target.value)} /></label>
    <label>Model year<input type="number" min={1980} max={2100} value={value.model_year ?? ""} onChange={e => set("model_year", e.target.value ? Number(e.target.value) : null)} /></label>
    <label>Capacity<input type="number" min={1} max={100} value={value.passenger_capacity ?? ""} onChange={e => set("passenger_capacity", e.target.value ? Number(e.target.value) : null)} /></label>
    <label>Service status<select value={value.service_status} onChange={e => set("service_status", e.target.value as ServiceStatus)}><option value="available">Available</option><option value="maintenance">Maintenance</option><option value="out_of_service">Out of service</option></select></label>
    {error && <p className="vehicle-form__error" role="alert">{error}</p>}
    <footer><button type="button" disabled={busy} onClick={onCancel}>Cancel</button><button className="vehicle-primary" disabled={busy}>{busy ? "Saving…" : "Save vehicle"}</button></footer>
  </form>;
}

export function VehicleRegistry() {
  const { user } = useAuth();
  const canManage = user?.role === "super_admin";
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [type, setType] = useState("");
  const [status, setStatus] = useState("");
  const [active, setActive] = useState("");
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [selected, setSelected] = useState<Vehicle | null>(null);
  const [mode, setMode] = useState<"add" | "edit" | "view" | "activate" | null>(null);
  const [saving, setSaving] = useState(false);
  const [mutationError, setMutationError] = useState("");
  const loadControllerRef = useRef<AbortController | null>(null);
  const savingRef = useRef(false);

  const load = useCallback(async () => {
    loadControllerRef.current?.abort();
    const controller = new AbortController();
    loadControllerRef.current = controller;
    setLoading(true); setError("");
    const params = new URLSearchParams({
      limit: String(pageSize),
      offset: String(offset),
    });
    if (search.trim()) params.set("search", search.trim());
    if (type) params.set("vehicle_type", type);
    if (status) params.set("service_status", status);
    if (active) params.set("is_active", active);
    try {
      const result = await listVehicles(params, controller.signal);
      if (loadControllerRef.current === controller) {
        setVehicles(result.data); setTotal(result.meta.total);
      }
    }
    catch (reason) {
      if (reason instanceof Error && reason.name === "AbortError") return;
      if (loadControllerRef.current === controller) {
        setError(reason instanceof Error ? reason.message : "Unable to load vehicles.");
      }
    }
    finally {
      if (loadControllerRef.current === controller) setLoading(false);
    }
  }, [search, type, status, active, offset]);
  useEffect(() => {
    void load();
    return () => loadControllerRef.current?.abort();
  }, [load]);
  const close = useCallback(() => {
    if (savingRef.current) return;
    setMode(null); setSelected(null); setMutationError("");
  }, []);
  const save = async (value: VehicleInput) => {
    if (savingRef.current) return;
    savingRef.current = true;
    setSaving(true); setMutationError("");
    try {
      if (mode === "edit" && selected) await updateVehicle(selected.id, value);
      else await createVehicle(value);
      setNotice(mode === "edit" ? "Vehicle updated." : "Vehicle added.");
      savingRef.current = false;
      close(); await load();
    } catch (reason) { setMutationError(reason instanceof Error ? reason.message : "Unable to save vehicle."); }
    finally { savingRef.current = false; setSaving(false); }
  };
  const toggleActive = async () => {
    if (!selected || savingRef.current) return;
    savingRef.current = true;
    setSaving(true); setMutationError("");
    try { await setVehicleActive(selected.id, !selected.is_active); setNotice(selected.is_active ? "Vehicle deactivated." : "Vehicle reactivated."); savingRef.current = false; close(); await load(); }
    catch (reason) { setMutationError(reason instanceof Error ? reason.message : "Unable to update vehicle."); }
    finally { savingRef.current = false; setSaving(false); }
  };
  return <section className="vehicle-registry">
    <header className="vehicle-registry__heading"><div><p>Fleet registry</p><h1>Vehicles</h1><span>Manage FTMS vehicle records and service availability.</span></div>{canManage && <button className="vehicle-primary" onClick={() => { setMutationError(""); setMode("add"); }}>Add vehicle</button>}</header>
    <div className="vehicle-summary" aria-label="Vehicle summary"><strong>{total}</strong><span>Total matching</span><strong>{vehicles.filter(v => v.is_active).length}</strong><span>Active on page</span><strong>{vehicles.filter(v => v.service_status === "maintenance").length}</strong><span>In maintenance</span></div>
    {notice && <p className="vehicle-notice" role="status">{notice}</p>}
    {error && <div className="vehicle-error" role="alert">{error}<button onClick={() => void load()}>Retry</button></div>}
    <div className="vehicle-filters">
      <label>Search<input placeholder="Code, plate, or name" value={search} onChange={e => { setOffset(0); setSearch(e.target.value); }} /></label>
      <label>Type<select value={type} onChange={e => { setOffset(0); setType(e.target.value); }}><option value="">All types</option>{["sedan","suv","van","shuttle","truck","other"].map(x => <option key={x}>{x}</option>)}</select></label>
      <label>Status<select value={status} onChange={e => { setOffset(0); setStatus(e.target.value); }}><option value="">All statuses</option><option value="available">Available</option><option value="maintenance">Maintenance</option><option value="out_of_service">Out of service</option></select></label>
      <label>Activity<select value={active} onChange={e => { setOffset(0); setActive(e.target.value); }}><option value="">All</option><option value="true">Active</option><option value="false">Inactive</option></select></label>
    </div>
    {loading ? <p className="vehicle-state" role="status">Loading vehicles…</p> : vehicles.length === 0 ? <div className="vehicle-state"><h2>No vehicles found</h2><p>Adjust the filters or add the first vehicle.</p></div> :
      <div className="vehicle-table-wrap"><table><thead><tr><th>Vehicle</th><th>Plate</th><th>Type</th><th>Service</th><th>Activity</th><th>Actions</th></tr></thead><tbody>{vehicles.map(vehicle => <tr key={vehicle.id}><td data-label="Vehicle"><strong>{vehicle.vehicle_code}</strong><small>{vehicle.display_name}</small></td><td data-label="Plate">{vehicle.plate_number ?? "—"}</td><td data-label="Type">{vehicle.vehicle_type ?? "—"}</td><td data-label="Service"><span className={`vehicle-badge vehicle-badge--${vehicle.service_status}`}>{vehicle.service_status.replace("_", " ")}</span></td><td data-label="Activity">{vehicle.is_active ? "Active" : "Inactive"}</td><td data-label="Actions"><button onClick={() => { setSelected(vehicle); setMode("view"); }}>View</button>{canManage && <><button onClick={() => { setMutationError(""); setSelected(vehicle); setMode("edit"); }}>Edit</button><button onClick={() => { setMutationError(""); setSelected(vehicle); setMode("activate"); }}>{vehicle.is_active ? "Deactivate" : "Reactivate"}</button></>}</td></tr>)}</tbody></table></div>}
    {!loading && total > pageSize && <nav className="vehicle-pagination" aria-label="Vehicle pages"><button disabled={offset === 0} onClick={() => setOffset(current => Math.max(0, current - pageSize))}>Previous</button><span>Showing {offset + 1}–{Math.min(offset + vehicles.length, total)} of {total}</span><button disabled={offset + pageSize >= total} onClick={() => setOffset(current => current + pageSize)}>Next</button></nav>}
    {(mode === "add" || mode === "edit") && <Modal title={mode === "add" ? "Add vehicle" : "Edit vehicle"} onClose={close}><VehicleForm vehicle={selected ?? undefined} busy={saving} error={mutationError} onCancel={close} onSave={save} /></Modal>}
    {mode === "view" && selected && <Modal title={selected.display_name} onClose={close}><dl className="vehicle-details"><dt>Vehicle code</dt><dd>{selected.vehicle_code}</dd><dt>Plate</dt><dd>{selected.plate_number ?? "Not recorded"}</dd><dt>Make and model</dt><dd>{[selected.make, selected.model].filter(Boolean).join(" ") || "Not recorded"}</dd><dt>Capacity</dt><dd>{selected.passenger_capacity ?? "Not recorded"}</dd></dl></Modal>}
    {mode === "activate" && selected && <Modal title={`${selected.is_active ? "Deactivate" : "Reactivate"} vehicle`} onClose={close}><p>{selected.is_active ? "New telemetry will be rejected while this vehicle is inactive. Existing telemetry remains unchanged." : "This vehicle will be eligible to submit telemetry again."}</p>{mutationError && <p className="vehicle-form__error" role="alert">{mutationError}</p>}<div className="vehicle-confirm"><button disabled={saving} onClick={close}>Cancel</button><button className="vehicle-primary" disabled={saving} onClick={() => void toggleActive()}>Confirm</button></div></Modal>}
  </section>;
}
