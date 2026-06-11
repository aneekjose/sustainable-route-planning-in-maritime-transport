# fuel_model.py
"""
Final Fuel & Emission Model
- Reads wind/wave/current from preprocess.get_environment()
- Computes segment-level fuel, CO2, and time
- Handles NaNs safely
- Lets user input: vessel type AND start/end coordinates
"""

import math
from typing import Tuple, List, Dict

# import get_environment from preprocess.py
try:
    from preprocess import get_environment
except Exception as e:
    raise RuntimeError("ERROR: preprocess.get_environment not found. Run preprocess.py first.")

# ---- Constants ----
KM_TO_NM = 0.539957
MPS_TO_KNOT = 1.943844
KNOT_TO_MPS = 0.514444
EPS = 1e-6

# multipliers for added resistance
WAVE_EFFECT_COEFF = 0.06      # 6% per 1 meter wave
WIND_EFFECT_COEFF = 0.04      # 4% per 10 knots headwind
SAFETY_WAVE_THRESHOLD_M = 4.0

CO2_KG_PER_KG_FUEL = 3.114

# default vessel presets
VESSEL_PRESETS = {
    "cargo":     {"service_speed": 14.0, "power_kw": 8000.0,  "sfc_g_per_kwh": 200.0},
    "container": {"service_speed": 22.0, "power_kw": 30000.0, "sfc_g_per_kwh": 195.0},
    "passenger": {"service_speed": 18.0, "power_kw": 6000.0,  "sfc_g_per_kwh": 210.0},
    "fishing":   {"service_speed": 10.0, "power_kw": 1200.0,  "sfc_g_per_kwh": 220.0},
}

# ---- Utility functions ----

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1 = math.radians(lat1); phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * R * math.asin(math.sqrt(a))

def heading_deg(lat1, lon1, lat2, lon2):
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dlon = math.radians(lon2 - lon1)
    x = math.sin(dlon)*math.cos(phi2)
    y = math.cos(phi1)*math.sin(phi2) - math.sin(phi1)*math.cos(phi2)*math.cos(dlon)
    hd = math.degrees(math.atan2(x, y))
    return (hd + 360) % 360

def project_vector(u, v, heading_deg):
    hd = math.radians(heading_deg)
    he = math.sin(hd)
    hn = math.cos(hd)
    return u * he + v * hn  # m/s

# ---- Fuel Model Core ----

def fuel_for_segment(lat1, lon1, lat2, lon2, vessel_params, env=None):
    """
    Computes fuel, CO2, time for a route segment.
    """

    # distance
    d_km = haversine_km(lat1, lon1, lat2, lon2)
    d_nm = d_km * KM_TO_NM

    # heading
    hd = heading_deg(lat1, lon1, lat2, lon2)

    # midpoint environment
    if env is None:
        latm = (lat1 + lat2) / 2
        lonm = (lon1 + lon2) / 2
        env = get_environment(latm, lonm)

    # ---- FIX NaNs ----
    for k in ["wind_u", "wind_v", "wave_height", "wave_dir", "wave_period", "current_u", "current_v"]:
        val = env.get(k, 0.0)
        if val is None or (isinstance(val, float) and math.isnan(val)):
            env[k] = 0.0

    # unpack environment
    u_wind = env["wind_u"]
    v_wind = env["wind_v"]
    swh = env["wave_height"]
    u_curr = env["current_u"]
    v_curr = env["current_v"]

    # project current
    curr_mps = project_vector(u_curr, v_curr, hd)
    curr_knots = curr_mps * MPS_TO_KNOT

    # vessel parameters
    v_through = vessel_params["service_speed"]
    P_service = vessel_params["power_kw"]
    sfc = vessel_params["sfc_g_per_kwh"]

    # ground speed
    v_ground = v_through + curr_knots
    if v_ground < 0.2:
        v_ground = 0.2

    # time (hours)
    time_h = d_nm / v_ground

    # power scaling (cubic law)
    power_kw = P_service * ((v_through / vessel_params["service_speed"]) ** 3)

    # wind effect
    wind_mps = project_vector(u_wind, v_wind, hd)
    wind_knots = wind_mps * MPS_TO_KNOT
    headwind = max(0.0, -wind_knots)

    wind_mult = 1.0 + WIND_EFFECT_COEFF * (headwind / 10)

    # wave effect
    wave_mult = 1.0 + WAVE_EFFECT_COEFF * swh

    # safety penalty
    safety = 1.0
    notes = []
    if swh >= SAFETY_WAVE_THRESHOLD_M:
        safety = 1.5
        notes.append("High wave penalty applied")

    total_mult = wind_mult * wave_mult * safety

    adj_power_kw = power_kw * total_mult

    # fuel mass (kg)
    fuel_kg = adj_power_kw * time_h * (sfc / 1000)
    co2_kg = fuel_kg * CO2_KG_PER_KG_FUEL

    return {
        "distance_km": d_km,
        "distance_nm": d_nm,
        "heading_deg": hd,
        "time_h": time_h,
        "v_ground_knots": v_ground,
        "current_knots": curr_knots,
        "power_kw": adj_power_kw,
        "fuel_kg": fuel_kg,
        "co2_kg": co2_kg,
        "wave_mult": wave_mult,
        "wind_mult": wind_mult,
        "safety_penalty": safety,
        "notes": notes
    }

# ---- Route Evaluation ----

def evaluate_route(origin, waypoints, dest, vessel_params):
    """
    origin -> waypoints -> destination
    returns total fuel, CO2, time
    """
    pts = [origin] + waypoints + [dest]

    total_fuel = 0
    total_co2 = 0
    total_time = 0
    segments = []

    for i in range(len(pts) - 1):
        a = pts[i]
        b = pts[i + 1]

        seg = fuel_for_segment(a[0], a[1], b[0], b[1], vessel_params)
        segments.append(seg)

        total_fuel += seg["fuel_kg"]
        total_co2 += seg["co2_kg"]
        total_time += seg["time_h"]

    return {
        "total_fuel_kg": total_fuel,
        "total_co2_kg": total_co2,
        "total_time_h": total_time,
        "segments": segments
    }

# ---- Vessel Input ----


def evaluate_full_route(route_points, vessel_params):

    total_fuel = 0
    total_co2 = 0
    total_time = 0
    total_distance = 0

    for i in range(len(route_points)-1):

        seg = fuel_for_segment(
            route_points[i][0],
            route_points[i][1],
            route_points[i+1][0],
            route_points[i+1][1],
            vessel_params
        )

        total_fuel += seg["fuel_kg"]
        total_co2 += seg["co2_kg"]
        total_time += seg["time_h"]
        total_distance += seg["distance_km"]

    return {
        "fuel": total_fuel,
        "co2": total_co2,
        "time": total_time,
        "distance": total_distance
    }

def get_vessel_params():
    print("\nSelect Vessel Type:")
    print("1. Cargo Ship")
    print("2. Container Ship")
    print("3. Passenger Ship")
    print("4. Fishing Vessel")
    print("5. Custom")

    c = input("Enter choice (1–5): ").strip()

    if c == "1":
        return VESSEL_PRESETS["cargo"]
    if c == "2":
        return VESSEL_PRESETS["container"]
    if c == "3":
        return VESSEL_PRESETS["passenger"]
    if c == "4":
        return VESSEL_PRESETS["fishing"]

    # custom
    speed = float(input("Enter ship speed (knots): "))
    power = float(input("Enter engine power (kW): "))
    sfc = float(input("Enter SFC (g/kWh) default 200: ") or 200)

    return {
        "service_speed": speed,
        "power_kw": power,
        "sfc_g_per_kwh": sfc
    }

# ---- MAIN EXECUTION ----

if __name__ == "__main__":

    print("\n=== SHIP FUEL & EMISSION CALCULATOR ===")

    # vessel selection
    vessel = get_vessel_params()
    print("\nUsing vessel:", vessel)

    # user input start/end
    print("\nEnter Start Coordinates:")
    lat1 = float(input("Start Latitude: "))
    lon1 = float(input("Start Longitude: "))

    print("\nEnter End Coordinates:")
    lat2 = float(input("End Latitude: "))
    lon2 = float(input("End Longitude: "))

    origin = (lat1, lon1)
    destination = (lat2, lon2)

    print("\nEvaluating route...\n")

    res = evaluate_route(origin, [], destination, vessel)

    # Output Result
    print("=== ROUTE RESULT ===")
    print("Total Fuel (kg):", res["total_fuel_kg"])
    print("Total CO2  (kg):", res["total_co2_kg"])
    print("Total Time (h):", res["total_time_h"])

    print("\n--- Segment Details ---")
    for i, seg in enumerate(res["segments"]):
        print(f"\nSegment {i+1}")
        for k, v in seg.items():
            print(f"  {k}: {v}")

