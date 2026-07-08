from fastapi import APIRouter
from ..services import get_dashboard_data, success

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/overview")
def overview():
    return success(get_dashboard_data()["overview"])


@router.get("/trends")
def trends():
    return success(get_dashboard_data()["trends"])


@router.get("/distribution")
def distribution():
    return success(get_dashboard_data()["distribution"])


@router.get("/rankings")
def rankings():
    return success(get_dashboard_data()["rankings"])


@router.get("/alarms")
def alarms():
    return success(get_dashboard_data()["alarms"])


@router.get("/all")
def all_data():
    return success(get_dashboard_data())
