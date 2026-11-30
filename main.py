import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from developer_service import (
    create_developer,
    delete_developer,
    get_all_developers,
    get_developer_by_id as fetch_developer_by_id,
    update_developer,
)
from organization_repo import (
    create_organization,
    delete_organization,
    get_all_organizations,
    get_organization_by_id,
    init_db,
    update_organization,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Simple FastAPI REST API", lifespan=lifespan)


class DeveloperCreate(BaseModel):
    salary: int = Field(..., gt=0, examples=[60000])
    role: str = Field(..., min_length=2, max_length=100, examples=["Backend Developer"])

    @field_validator("role")
    @classmethod
    def strip_role(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Role cannot be empty or whitespace")
        return cleaned


class Developer(DeveloperCreate):
    id: int = Field(..., gt=0)


class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255, examples=["Acme Corp"])
    address: str = Field(..., min_length=5, max_length=255, examples=["123 Main St, Delhi"])
    email: str = Field(..., max_length=255, examples=["contact@acme.com"])

    @field_validator("name", "address", "email")
    @classmethod
    def strip_and_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: str) -> str:
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value):
            raise ValueError("Invalid email address format")
        return value.lower()


class OrganizationResponse(OrganizationCreate):
    id: int = Field(..., gt=0)


@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {"message": "Welcome to FastAPI"}


# --- Developers (in-memory) ---


@app.get("/developers", response_model=list[Developer], status_code=status.HTTP_200_OK)
def get_developers():
    return get_all_developers()


@app.get("/developers/{developer_id}", response_model=Developer, status_code=status.HTTP_200_OK)
def get_developer_by_id(developer_id: int):
    dev = fetch_developer_by_id(developer_id)
    if not dev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Developer not found")
    return dev


@app.get("/developer", response_model=Developer, status_code=status.HTTP_200_OK)
def get_developer_by_query(id: int):
    dev = fetch_developer_by_id(id)
    if not dev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Developer not found")
    return dev


@app.post("/developers", response_model=Developer, status_code=status.HTTP_201_CREATED)
def add_developer(dev: DeveloperCreate):
    return create_developer(dev.salary, dev.role)


@app.put("/developers/{developer_id}", response_model=Developer, status_code=status.HTTP_200_OK)
def edit_developer(developer_id: int, dev: DeveloperCreate):
    updated = update_developer(developer_id, dev.salary, dev.role)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Developer not found")
    return updated


@app.delete("/developers/{developer_id}", status_code=status.HTTP_200_OK)
def remove_developer(developer_id: int):
    deleted = delete_developer(developer_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Developer not found")
    return {"message": "Developer deleted"}


# --- Organizations (MySQL) ---


@app.get("/organizations", response_model=list[OrganizationResponse], status_code=status.HTTP_200_OK)
def list_organizations():
    return get_all_organizations()


@app.get("/organizations/{organization_id}", response_model=OrganizationResponse, status_code=status.HTTP_200_OK)
def read_organization(organization_id: int):
    organization = get_organization_by_id(organization_id)
    if not organization:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    return organization


@app.post("/organizations", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def add_organization(org: OrganizationCreate):
    created = create_organization(org.name, org.address, org.email)
    if not created:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create organization",
        )
    return created


@app.put("/organizations/{organization_id}", response_model=OrganizationResponse, status_code=status.HTTP_200_OK)
def edit_organization(organization_id: int, org: OrganizationCreate):
    updated = update_organization(organization_id, org.name, org.address, org.email)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    return updated


@app.delete("/organizations/{organization_id}", status_code=status.HTTP_200_OK)
def remove_organization(organization_id: int):
    deleted = delete_organization(organization_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    return {"message": "Organization deleted"}
