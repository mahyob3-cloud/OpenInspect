from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from openinspect.config import API_PREFIX
from openinspect.database import Base, engine, get_db
from openinspect import models, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OpenInspect API",
    version="0.1.0",
    description=(
        "Open-source industrial inspection management API. "
        "This software is an organizational tool, not a certification or safety approval."
    ),
)


def commit_or_conflict(db: Session, message: str):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=message) from exc


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "openinspect", "version": app.version}


@app.post(f"{API_PREFIX}/equipment", response_model=schemas.EquipmentRead,
          status_code=status.HTTP_201_CREATED, tags=["equipment"])
def create_equipment(payload: schemas.EquipmentCreate, db: Session = Depends(get_db)):
    item = models.Equipment(**payload.model_dump())
    db.add(item)
    commit_or_conflict(db, "An equipment item with this asset_reference already exists.")
    db.refresh(item)
    return item


@app.get(f"{API_PREFIX}/equipment", response_model=list[schemas.EquipmentRead], tags=["equipment"])
def list_equipment(
    q: str | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(models.Equipment).order_by(models.Equipment.id).offset(offset).limit(limit)
    if q:
        stmt = stmt.where(
            models.Equipment.name.ilike(f"%{q}%")
            | models.Equipment.asset_reference.ilike(f"%{q}%")
            | models.Equipment.category.ilike(f"%{q}%")
        )
    return list(db.scalars(stmt).all())


@app.get(f"{API_PREFIX}/equipment/{{equipment_id}}", response_model=schemas.EquipmentRead,
         tags=["equipment"])
def get_equipment(equipment_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Equipment, equipment_id)
    if not item:
        raise HTTPException(404, "Equipment not found")
    return item


@app.post(f"{API_PREFIX}/inspectors", response_model=schemas.InspectorRead,
          status_code=201, tags=["inspectors"])
def create_inspector(payload: schemas.InspectorCreate, db: Session = Depends(get_db)):
    item = models.Inspector(**payload.model_dump())
    db.add(item)
    commit_or_conflict(db, "An inspector with this email already exists.")
    db.refresh(item)
    return item


@app.get(f"{API_PREFIX}/inspectors", response_model=list[schemas.InspectorRead],
         tags=["inspectors"])
def list_inspectors(db: Session = Depends(get_db)):
    return list(db.scalars(select(models.Inspector).order_by(models.Inspector.id)).all())


@app.post(f"{API_PREFIX}/inspections", response_model=schemas.InspectionRead,
          status_code=201, tags=["inspections"])
def create_inspection(payload: schemas.InspectionCreate, db: Session = Depends(get_db)):
    if not db.get(models.Equipment, payload.equipment_id):
        raise HTTPException(404, "Equipment not found")
    if not db.get(models.Inspector, payload.inspector_id):
        raise HTTPException(404, "Inspector not found")
    item = models.Inspection(**payload.model_dump())
    db.add(item)
    commit_or_conflict(db, "An inspection with this reference already exists.")
    db.refresh(item)
    return item


@app.get(f"{API_PREFIX}/inspections", response_model=list[schemas.InspectionRead], tags=["inspections"])
def list_inspections(
    status_filter: str | None = Query(None, alias="status"),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = (
        select(models.Inspection)
        .options(joinedload(models.Inspection.findings))
        .order_by(models.Inspection.scheduled_date.desc())
        .offset(offset).limit(limit)
    )
    if status_filter:
        stmt = stmt.where(models.Inspection.status == status_filter)
    return list(db.scalars(stmt).unique().all())


@app.get(f"{API_PREFIX}/inspections/{{inspection_id}}",
         response_model=schemas.InspectionRead, tags=["inspections"])
def get_inspection(inspection_id: int, db: Session = Depends(get_db)):
    item = db.scalar(
        select(models.Inspection)
        .where(models.Inspection.id == inspection_id)
        .options(joinedload(models.Inspection.findings))
    )
    if not item:
        raise HTTPException(404, "Inspection not found")
    return item


@app.post(f"{API_PREFIX}/inspections/{{inspection_id}}/findings",
          response_model=schemas.FindingRead, status_code=201, tags=["findings"])
def create_finding(
    inspection_id: int, payload: schemas.FindingCreate, db: Session = Depends(get_db)
):
    if not db.get(models.Inspection, inspection_id):
        raise HTTPException(404, "Inspection not found")
    item = models.Finding(inspection_id=inspection_id, **payload.model_dump())
    db.add(item)
    commit_or_conflict(db, "A finding with this reference already exists.")
    db.refresh(item)
    return item


@app.get(f"{API_PREFIX}/inspections/{{inspection_id}}/findings",
         response_model=list[schemas.FindingRead], tags=["findings"])
def list_findings(inspection_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Inspection, inspection_id):
        raise HTTPException(404, "Inspection not found")
    stmt = select(models.Finding).where(
        models.Finding.inspection_id == inspection_id
    ).order_by(models.Finding.id)
    return list(db.scalars(stmt).all())


@app.get(f"{API_PREFIX}/inspections/{{inspection_id}}/report",
         response_model=schemas.InspectionReport, tags=["reports"])
def get_inspection_report(inspection_id: int, db: Session = Depends(get_db)):
    item = db.scalar(
        select(models.Inspection)
        .where(models.Inspection.id == inspection_id)
        .options(joinedload(models.Inspection.findings), joinedload(models.Inspection.equipment),
                 joinedload(models.Inspection.inspector))
    )
    if not item:
        raise HTTPException(404, "Inspection not found")
    findings = item.findings
    inspection_data = schemas.InspectionRead.model_validate(item)
    return schemas.InspectionReport(
        generated_at=datetime.now(timezone.utc),
        inspection=inspection_data,
        equipment=schemas.EquipmentRead.model_validate(item.equipment),
        inspector=schemas.InspectorRead.model_validate(item.inspector),
        findings_count=len(findings),
        open_findings_count=sum(f.status != "closed" for f in findings),
        disclaimer=(
            "This report is generated from user-entered data. It is not a certificate, "
            "statutory inspection approval, or independent technical judgment."
        ),
    )
