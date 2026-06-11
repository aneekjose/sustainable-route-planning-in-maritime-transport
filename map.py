import folium
import pandas as pd

from route_loader import get_route_file


def load_route(csv_file):
    """
    Load route CSV into list of (lat, lon)
    """
    df = pd.read_csv(csv_file)

    route = []

    for _, row in df.iterrows():
        route.append(
            (
                float(row["lat"]),
                float(row["lon"])
            )
        )

    return route


def create_route_map(
    baseline_csv,
    optimized_csv,
    output_html="route_comparison.html"
):
    """
    Display:
    - Baseline Route (Blue)
    - Optimized Route (Red)
    - Start Port
    - End Port
    """

    baseline_route = load_route(
        baseline_csv
    )

    optimized_route = load_route(
        optimized_csv
    )

    start_point = baseline_route[0]
    end_point = baseline_route[-1]

    center_lat = (
        start_point[0] + end_point[0]
    ) / 2

    center_lon = (
        start_point[1] + end_point[1]
    ) / 2

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=5,
        tiles="CartoDB positron"
    )

    # --------------------------------------------------
    # BASELINE ROUTE
    # --------------------------------------------------

    folium.PolyLine(
        baseline_route,
        color="blue",
        weight=5,
        opacity=0.8,
        tooltip="Current Ship Route"
    ).add_to(m)

    # --------------------------------------------------
    # OPTIMIZED ROUTE
    # --------------------------------------------------

    folium.PolyLine(
        optimized_route,
        color="red",
        weight=5,
        opacity=0.8,
        tooltip="Optimized Route"
    ).add_to(m)

    # --------------------------------------------------
    # START PORT
    # --------------------------------------------------

    folium.Marker(
        start_point,
        popup="Start Port",
        icon=folium.Icon(
            color="green",
            icon="play"
        )
    ).add_to(m)

    # --------------------------------------------------
    # END PORT
    # --------------------------------------------------

    folium.Marker(
        end_point,
        popup="Destination Port",
        icon=folium.Icon(
            color="red",
            icon="flag"
        )
    ).add_to(m)

    # --------------------------------------------------
    # BASELINE WAYPOINTS
    # --------------------------------------------------

    for i, point in enumerate(
        baseline_route
    ):

        folium.CircleMarker(
            location=point,
            radius=4,
            color="blue",
            fill=True,
            fill_opacity=1,
            popup=f"Baseline WP {i+1}"
        ).add_to(m)

    # --------------------------------------------------
    # OPTIMIZED WAYPOINTS
    # --------------------------------------------------

    for i, point in enumerate(
        optimized_route
    ):

        folium.CircleMarker(
            location=point,
            radius=4,
            color="red",
            fill=True,
            fill_opacity=1,
            popup=f"Optimized WP {i+1}"
        ).add_to(m)

    # --------------------------------------------------
    # FIT MAP TO ROUTES
    # --------------------------------------------------

    all_points = (
        baseline_route +
        optimized_route
    )

    m.fit_bounds(all_points)

    # --------------------------------------------------
    # LEGEND
    # --------------------------------------------------

    legend_html = """
    <div style="
    position: fixed;
    bottom: 50px;
    left: 50px;
    width: 250px;
    height: 140px;
    background-color: white;
    border:2px solid grey;
    z-index:9999;
    padding:10px;
    font-size:14px;
    ">
    <b>Route Legend</b><br><br>
    🔵 Baseline Route<br>
    🔴 Optimized Route<br>
    🟢 Start Port<br>
    🚩 Destination Port
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(
            legend_html
        )
    )

    m.save(
        output_html
    )

    print(
        f"\nMap saved as: {output_html}"
    )


if __name__ == "__main__":

    print("\nAvailable Ports")
    print("1. Kochi")
    print("2. Dubai")
    print("3. Mumbai")
    print("4. Singapore")
    print("5. Colombo")

    PORTS = {
        "1": "Kochi",
        "2": "Dubai",
        "3": "Mumbai",
        "4": "Singapore",
        "5": "Colombo"
    }

    start_choice = input(
        "\nSelect Start Port Number: "
    )

    end_choice = input(
        "Select Destination Port Number: "
    )

    start_port = PORTS.get(
        start_choice
    )

    end_port = PORTS.get(
        end_choice
    )

    if (
        start_port is None
        or
        end_port is None
    ):
        raise ValueError(
            "Invalid port selection"
        )

    baseline_csv = get_route_file(
        start_port,
        end_port
    )

    if baseline_csv is None:
        raise ValueError(
            f"No route found for "
            f"{start_port} -> {end_port}"
        )

    create_route_map(
        baseline_csv=baseline_csv,
        optimized_csv="best_route.csv",
        output_html="route_comparison.html"
    )