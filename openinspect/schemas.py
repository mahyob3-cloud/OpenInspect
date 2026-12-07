from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class EquipmentCreate(BaseModel):
    asset_reference: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=2, max_length=160)
    category: str = Field(min_length=2, max_length=100)
    manufacturer: str | None = None
    serial_number: str | None = None
    location: str | None = None


class EquipmentRead(ORMModel):
    id: int
    asset_reference: str
    name: str
    category: str
    manufacturer: str | None
    serial_number: str | None
    location: str | None
    created_at: datetime


class InspectorCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: str | None = None
    qualifications: str | None = None


class InspectorRead(ORMModel):
    id: int
    full_name: str
    email: str | None
    qualifications: str | None
    active: int


class InspectionCreate(BaseModel):
    reference: str = Field(min_length=2, max_length=80)
    equipment_id: int
    inspector_id: int
    inspection_type: str = Field(min_length=2, max_length=120)
    scheduled_date: date
    status: Literal["planned", "in_progress", "completed", "cancelled"] = "planned"
    summary: str | None = None


class FindingCreate(BaseModel):
    reference: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=5)
    severity: Literal["minor", "major", "critical"] = "minor"
    status: Literal["open", "in_progress", "closed"] = "open"
    corrective_action: str | None = None
    due_date: date | None = None


class FindingRead(ORMModel):
    id: int
    inspection_id: int
    reference: str
    description: str
    severity: str
    status: str
    corrective_action: str | None
    due_date: date | None
    created_at: datetime


class InspectionRead(ORMModel):
    id: int
    reference: str
    equipment_id: int
    inspector_id: int
    inspection_type: str
    scheduled_date: date
    status: str
    summary: str | None
    created_at: datetime
    findings: list[FindingRead] = []


class InspectionReport(BaseModel):
    generated_at: datetime
    inspection: InspectionRead
    equipment: EquipmentRead
    inspector: InspectorRead
    findings_count: int
    open_findings_count: int
    disclaimer: str
