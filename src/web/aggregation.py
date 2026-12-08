from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from libRunning import get_routes, get_aggregation, RouteModel, SectionsModel, get_aggregation_grades, GradeModel, get_aggregations

from src.model.section import SectionDates
from src.model.grade import Grade
from src.service.cache import AppCache

router = APIRouter(prefix = "/aggregation")
templates = Jinja2Templates(directory="src/templates")

def prepare_aggregation(path: str, name: str, route: RouteModel) -> SectionDates:
    # mark from cache
    cache = AppCache(route=route.name)
    mark: str = cache.get_mark() or ""
    aggregation_map: dict[str, SectionsModel] = get_aggregation(route, name, mark)
    aggregation = aggregation_map[path]
    aggregation_obj: SectionDates = SectionDates()
    for date, values in aggregation.date_sections.items():
        aggregation_obj.add_date(date, values)
    aggregation_obj.prepare()
    return aggregation_obj

@router.get("/{path}/{name}", response_class=HTMLResponse)
def show_aggregation(request: Request, path: str, name: str, route: str) -> Any:
    route_obj = RouteModel(name=route, description="")
    routes = get_routes()
    routes_list = [{"name": route.name, "description": route.description} for route in routes]
    aggregation_obj: SectionDates = prepare_aggregation(path, name, route_obj)
    grades: list[GradeModel] = get_aggregation_grades(route_obj, path, name)
    cache = AppCache(route=route_obj.name)
    mark: str = cache.get_mark() or ""

    return templates.TemplateResponse(
        request=request, name="aggregation.html", context={"aggregation_name": name, "route_name": route,
                                                           "routes": routes_list, "aggregation": aggregation_obj,
                                                           "aggregation_grades": Grade.convert(grades),
                                                           "mark": mark}
    )

@router.get("", response_class=HTMLResponse)
def show_aggregations(request: Request, route: str) -> Any:
    route_obj = RouteModel(name=route, description="")
    routes = get_routes()
    routes_list = [{"name": route.name, "description": route.description} for route in routes]
    aggregations = get_aggregations(route_obj)
    return templates.TemplateResponse(
        request=request, name="aggregations.html", context={"route_name": route, "routes": routes_list,
                                                            "aggregations": aggregations}
    )
