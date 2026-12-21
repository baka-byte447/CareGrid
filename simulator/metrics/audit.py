from collections import defaultdict

from simulator.hospital.allocation_rules import candidate_bed_types


def audit_violations(engine, as_of=None) -> dict[str, int]:
    """Check admission constraints and count each later conflicting stay per resource."""
    state = engine.state
    horizon = as_of if as_of is not None else state.current_time
    counts = {"acuity_tier": 0, "isolation": 0, "ventilator": 0, "double_booking": 0}
    stays = defaultdict(list)

    for p in engine.patients.values():
        start = p.admission_time
        if start is None:
            continue
        bed = state.beds.get(p.bed_id)
        # Includes the effective tier recorded during eligible isolation overflow.
        acuity = p.admission_acuity if p.admission_acuity is not None else p.acuity
        try:
            allowed = candidate_bed_types(acuity)
        except ValueError:
            allowed = []
        if bed is None or bed.bed_type not in allowed:
            counts["acuity_tier"] += 1
        if p.isolation_required and (bed is None or not bed.isolation_capable):
            counts["isolation"] += 1
        if p.ventilator_required:
            device = state.equipment.get(p.equipment_id)
            if device is None or device.type != "VENTILATOR":
                counts["ventilator"] += 1

        # The engine can schedule discharge beyond the measurement horizon.
        end = p.discharge_time or horizon
        if horizon is not None and end > horizon:
            end = horizon
        if end is None or end <= start:
            continue
        if p.bed_id:
            stays["bed", p.bed_id].append((start, end))
        if p.equipment_id:
            stays["device", p.equipment_id].append((start, end))

    for intervals in stays.values():
        latest_end = None
        for start, end in sorted(intervals):
            if latest_end is not None and start < latest_end:
                counts["double_booking"] += 1
            if latest_end is None or end > latest_end:
                latest_end = end

    counts["total"] = sum(counts.values())
    return counts
