from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
import json
import os

app = FastAPI(title="Countries API", version="1.0.0")

class Country(BaseModel):
    id: int
    name: str
    language: str
    population: int
    area: float
    capital: str

class CountryCreate(BaseModel):
    name: str
    language: str
    population: int
    area: float
    capital: str

class CountryUpdate(BaseModel):
    name: Optional[str] = None
    language: Optional[str] = None
    population: Optional[int] = None
    area: Optional[float] = None
    capital: Optional[str] = None

DATA_FILE = "data/countries.json"

def load_countries():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_countries(countries):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(countries, f, ensure_ascii=False, indent=2)

@app.get("/")
async def root():
    return {"message": "Countries API", "docs": "/docs"}

@app.get("/countries", response_model=List[Country])
async def get_countries(
    language: Optional[str] = Query(None),
    min_population: Optional[int] = Query(None),
    max_population: Optional[int] = Query(None),
):
    countries = load_countries()
    if language:
        countries = [c for c in countries if c["language"].lower() == language.lower()]
    if min_population:
        countries = [c for c in countries if c["population"] >= min_population]
    if max_population:
        countries = [c for c in countries if c["population"] <= max_population]
    return countries

@app.post("/countries", response_model=Country)
async def create_country(country: CountryCreate):
    countries = load_countries()
    new_id = max([c["id"] for c in countries], default=0) + 1
    new_country = {"id": new_id, **country.dict()}
    countries.append(new_country)
    save_countries(countries)
    return new_country

@app.patch("/countries/{country_id}", response_model=Country)
async def update_country(country_id: int, update: CountryUpdate):
    countries = load_countries()
    for i, country in enumerate(countries):
        if country["id"] == country_id:
            data = update.dict(exclude_unset=True)
            countries[i] = {**country, **data}
            save_countries(countries)
            return countries[i]
    raise HTTPException(status_code=404, detail="Country not found")

@app.delete("/countries/{country_id}")
async def delete_country(country_id: int):
    countries = load_countries()
    for i, country in enumerate(countries):
        if country["id"] == country_id:
            countries.pop(i)
            save_countries(countries)
            return {"message": "Deleted"}
    raise HTTPException(status_code=404, detail="Country not found")

@app.patch("/countries/update-language")
async def update_language(
    language_old: str = Query(...),
    language_new: str = Query(...),
):
    countries = load_countries()
    updated_ids = []
    for country in countries:
        if country["language"] == language_old:
            country["language"] = language_new
            updated_ids.append(country["id"])
    if updated_ids:
        save_countries(countries)
        return {"updated_ids": updated_ids}
    return {"message": "Not found"}
