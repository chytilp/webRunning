from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from libRunning import (RouteModel, get_routes, get_route_paths)

router = APIRouter(prefix = "/menu")
templates = Jinja2Templates(directory="src/templates")

@router.get("", response_class=HTMLResponse)
def show_menu(request: Request, route: str) -> Any:
    route_obj = RouteModel(name=route, description="")
    routes = get_routes()
    routes_list = [{"name": route.name, "description": route.description} for route in routes]
    paths: list[str] = get_route_paths(route_obj)

    context = {"route_name": route, "routes": routes_list, "route": route_obj, "paths": paths}

    return templates.TemplateResponse(
        request=request, name="menu.html", context=context)