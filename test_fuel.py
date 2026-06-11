from route_loader import (
    get_route_file,
    load_route
)

from fuel_model import (
    evaluate_full_route,
    VESSEL_PRESETS
)

route_file = get_route_file(
    "Kochi",
    "Dubai"
)

route = load_route(route_file)

vessel = VESSEL_PRESETS["container"]

result = evaluate_full_route(
    route,
    vessel
)

print(result)