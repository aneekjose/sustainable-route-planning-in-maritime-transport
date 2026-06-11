import csv
import os

def load_route(route_file):

    route = []

    with open(route_file, "r") as f:

        reader = csv.DictReader(f)

        for row in reader:

            route.append(
                (
                    float(row["lat"]),
                    float(row["lon"])
                )
            )

    return route


def get_route_file(
    start_port,
    end_port,
    index_file="data/routes_index.csv"
):

    with open(index_file, "r") as f:

        reader = csv.DictReader(f)

        for row in reader:

            if (
                row["start_port"] == start_port
                and
                row["end_port"] == end_port
            ):

                return os.path.join(
                    "routes",
                    row["route_file"]
                )

    return None