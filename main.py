from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from developer_service import developers
from organization_repo import (
    create_organization,
    delete_organization,
    get_all_organizations,
    get_organization_by_id,
    init_db,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Simple FastAPI REST API", lifespan=lifespan)


class OrganizationCreate(BaseModel):
    name: str
    address: str
    email: str


@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}


# --- Developers (in-memory) ---


@app.get("/developers")
def get_developers():
    return developers


@app.get("/developers/{developer_id}")
def get_developer_by_id(developer_id: int):
    for dev in developers:
        if dev["id"] == developer_id:
            return dev
    raise HTTPException(status_code=404, detail="Developer not found")


@app.get("/developer")
def get_developer_by_query(id: int):
    for dev in developers:
        if dev["id"] == id:
            return dev
    raise HTTPException(status_code=404, detail="Developer not found")


# --- Organizations (MySQL) ---


@app.get("/organizations")
def list_organizations():
    return get_all_organizations()


@app.get("/organizations/{organization_id}")
def read_organization(organization_id: int):
    organization = get_organization_by_id(organization_id)
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization


@app.post("/organizations", status_code=201)
def add_organization(org: OrganizationCreate):
    created = create_organization(org.name, org.address, org.email)
    if not created:
        raise HTTPException(status_code=500, detail="Failed to create organization")
    return created


@app.delete("/organizations/{organization_id}")
def remove_organization(organization_id: int):
    deleted = delete_organization(organization_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Organization not found")
    return {"message": "Organization deleted"}
