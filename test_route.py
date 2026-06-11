from route_loader import (
    get_route_file,
    load_route
)

route_file = get_route_file(
    "Kochi",
    "Dubai"
)

print(route_file)

route = load_route(route_file)

print(route)