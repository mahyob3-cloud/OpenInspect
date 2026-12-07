def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def create_equipment_and_inspector(client):
    equipment = client.post("/api/v1/equipment", json={
        "asset_reference": "CRN-001",
        "name": "Overhead crane",
        "category": "Lifting equipment",
        "location": "Workshop A",
    })
    inspector = client.post("/api/v1/inspectors", json={
        "full_name": "Alex Inspector",
        "email": "alex@example.test",
        "qualifications": "Sample qualification record",
    })
    assert equipment.status_code == 201
    assert inspector.status_code == 201
    return equipment.json()["id"], inspector.json()["id"]


def test_equipment_duplicate_reference_returns_conflict(client):
    payload = {
        "asset_reference": "PUMP-01",
        "name": "Pump",
        "category": "Rotating equipment",
    }
    assert client.post("/api/v1/equipment", json=payload).status_code == 201
    response = client.post("/api/v1/equipment", json=payload)
    assert response.status_code == 409


def test_inspection_findings_and_report_workflow(client):
    equipment_id, inspector_id = create_equipment_and_inspector(client)

    inspection = client.post("/api/v1/inspections", json={
        "reference": "INSP-2026-001",
        "equipment_id": equipment_id,
        "inspector_id": inspector_id,
        "inspection_type": "Visual inspection",
        "scheduled_date": "2026-12-10",
    })
    assert inspection.status_code == 201
    inspection_id = inspection.json()["id"]

    finding = client.post(f"/api/v1/inspections/{inspection_id}/findings", json={
        "reference": "F-001",
        "description": "Guard fixing requires attention.",
        "severity": "major",
        "corrective_action": "Repair and submit evidence.",
        "status": "open",
    })
    assert finding.status_code == 201

    report = client.get(f"/api/v1/inspections/{inspection_id}/report")
    assert report.status_code == 200
    assert report.json()["findings_count"] == 1
    assert report.json()["open_findings_count"] == 1
    assert report.json()["equipment"]["asset_reference"] == "CRN-001"


def test_inspection_requires_existing_equipment(client):
    response = client.post("/api/v1/inspections", json={
        "reference": "INSP-404",
        "equipment_id": 999,
        "inspector_id": 999,
        "inspection_type": "Visual inspection",
        "scheduled_date": "2026-12-10",
    })
    assert response.status_code == 404


def test_invalid_finding_severity_is_rejected(client):
    equipment_id, inspector_id = create_equipment_and_inspector(client)
    inspection = client.post("/api/v1/inspections", json={
        "reference": "INSP-2026-002",
        "equipment_id": equipment_id,
        "inspector_id": inspector_id,
        "inspection_type": "Visual inspection",
        "scheduled_date": "2026-12-10",
    }).json()
    response = client.post(f"/api/v1/inspections/{inspection['id']}/findings", json={
        "reference": "F-BAD",
        "description": "An invalid severity test finding.",
        "severity": "catastrophic",
    })
    assert response.status_code == 422
