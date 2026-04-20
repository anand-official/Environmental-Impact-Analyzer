from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.dependencies import cache_store, get_db
from api.schemas import CitiesResponse, ImpactResponse, TopPollutedResponse, TrendResponse
from api.services import get_cities, get_city_trend, get_latest_impact, get_top_polluted


router = APIRouter(tags=["environment"])


@router.get("/cities", response_model=CitiesResponse)
def list_cities(session: Session = Depends(get_db)) -> CitiesResponse:
    cities = cache_store.get_or_set("cities", lambda: get_cities(session))
    return CitiesResponse(cities=cities)


@router.get("/impact/{city}", response_model=ImpactResponse)
def city_impact(city: str, session: Session = Depends(get_db)) -> ImpactResponse:
    try:
        payload = get_latest_impact(session, city)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ImpactResponse(**payload)


@router.get("/top-polluted", response_model=TopPollutedResponse)
def top_polluted(
    limit: int = Query(default=10, ge=1, le=50),
    session: Session = Depends(get_db),
) -> TopPollutedResponse:
    cities = get_top_polluted(session, limit=limit)
    return TopPollutedResponse(cities=cities)


@router.get("/trend/{city}", response_model=TrendResponse)
def city_trend(
    city: str,
    days: int = Query(default=14, ge=1, le=60),
    session: Session = Depends(get_db),
) -> TrendResponse:
    points = get_city_trend(session, city, days)
    return TrendResponse(city=city, points=points)
