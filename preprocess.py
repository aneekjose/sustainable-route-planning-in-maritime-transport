# import xarray as xr
# import numpy as np

# # -------------------------------------------------------
# # USER CONFIGURATION
# # -------------------------------------------------------

# # File paths
# ERA5_WIND_FILE = "Data\\data_stream-oper_stepType-instant.nc"
# ERA5_WAVE_FILE = "Data\\data_stream-wave_stepType-instant.nc"
# HYCOM_FILE = "Data\\uv3z_2022.nc4"

# # Region of Interest (adjust if needed)
# NORTH = 20
# SOUTH = 5
# WEST = 60
# EAST = 80

# # -------------------------------------------------------
# # LOAD ERA5 WIND & WAVE DATA
# # -------------------------------------------------------

# print("Loading ERA5 WIND dataset...")
# era5_wind = xr.open_dataset(ERA5_WIND_FILE)

# print("Loading ERA5 WAVE dataset...")
# era5_wave = xr.open_dataset(ERA5_WAVE_FILE)

# print("\nMerging ERA5 datasets...")
# era5 = xr.merge([era5_wind, era5_wave])

# # ERA5 latitude is descending, and merge may break order → FIX BY SORTING
# print("Sorting ERA5 lat/lon to ensure correct slicing...")
# era5 = era5.sortby("latitude", ascending=False)
# era5 = era5.sortby("longitude", ascending=True)

# print("\nERA5 variables found:")
# print(list(era5.variables))

# # Subset era5 to bounding box
# era5_sub = era5.sel(
#     latitude=slice(NORTH, SOUTH),   # descending lat
#     longitude=slice(WEST, EAST)     # ascending lon
# )

# print("\nERA5 subset loaded with shapes:")
# for var in era5_sub.data_vars:
#     print(f"{var}: {era5_sub[var].shape}")

# # -------------------------------------------------------
# # LOAD HYCOM DATA
# # -------------------------------------------------------

# print("\nLoading HYCOM dataset...")
# hycom = xr.open_dataset(HYCOM_FILE)

# print("\nHYCOM variables found:")
# print(list(hycom.variables))

# # HYCOM lat is ascending (normal)
# # Select surface layer automatically
# if "depth" in hycom.dims:
#     hycom = hycom.sel(depth=0)

# # Subset HYCOM to bounding box
# hycom_sub = hycom.sel(
#     lat=slice(SOUTH, NORTH),
#     lon=slice(WEST, EAST)
# )

# print("\nHYCOM subset loaded with shapes:")
# for var in hycom_sub.data_vars:
#     print(f"{var}: {hycom_sub[var].shape}")

# # -------------------------------------------------------
# # UNIFIED INTERPOLATION FUNCTION FOR GA
# # -------------------------------------------------------

# def get_environment(lat, lon):
#     """
#     Interpolate ERA5 + HYCOM variables for fuel model & GA fitness.
#     """

#     # ---- ERA5 ----
#     u10 = float(era5_sub['u10'].sel(latitude=lat, longitude=lon, method='nearest'))
#     v10 = float(era5_sub['v10'].sel(latitude=lat, longitude=lon, method='nearest'))
#     swh = float(era5_sub['swh'].sel(latitude=lat, longitude=lon, method='nearest'))
#     mwd = float(era5_sub['mwd'].sel(latitude=lat, longitude=lon, method='nearest'))
#     mwp = float(era5_sub['mwp'].sel(latitude=lat, longitude=lon, method='nearest'))

#     # ---- HYCOM ----
#     u_current = float(hycom_sub['water_u'].sel(lat=lat, lon=lon, method='nearest'))
#     v_current = float(hycom_sub['water_v'].sel(lat=lat, lon=lon, method='nearest'))

#     return {
#         "wind_u": u10,
#         "wind_v": v10,
#         "wave_height": swh,
#         "wave_dir": mwd,
#         "wave_period": mwp,
#         "current_u": u_current,
#         "current_v": v_current
#     }

# # -------------------------------------------------------
# # TEST SAMPLE POINT
# # -------------------------------------------------------

# test_lat = 12.5
# test_lon = 74.5

# print("\nTesting interpolation at sample point:", test_lat, test_lon)
# env = get_environment(test_lat, test_lon)
# print(env)

# print("\nPreprocessing COMPLETE. Data is ready for fuel model + GA.")














import xarray as xr
import numpy as np

# -------------------------------------------------------
# USER CONFIGURATION
# -------------------------------------------------------

# File paths
ERA5_WIND_FILE = "Data\\data_stream-oper_stepType-instant.nc"
ERA5_WAVE_FILE = "Data\\data_stream-wave_stepType-instant.nc"
HYCOM_FILE = "Data\\uv3z_2022.nc4"


# Region of Interest (change if needed)
NORTH = 20
SOUTH = 5
WEST = 60
EAST = 80

# -------------------------------------------------------
# LOAD ERA5 WIND & WAVE DATA
# -------------------------------------------------------

print("Loading ERA5 WIND dataset...")
era5_wind = xr.open_dataset(ERA5_WIND_FILE)

print("Loading ERA5 WAVE dataset...")
era5_wave = xr.open_dataset(ERA5_WAVE_FILE)

print("\nMerging ERA5 datasets...")
era5 = xr.merge([era5_wind, era5_wave])

# FIX — Ensure correct lat/lon ordering
print("Sorting ERA5 lat/lon...")
era5 = era5.sortby("latitude", ascending=False)  # ERA5 lat is descending
era5 = era5.sortby("longitude", ascending=True)

print("\nERA5 variables found:")
print(list(era5.variables))

# Subset ERA5 (after sorting)
era5_sub = era5.sel(
    latitude=slice(NORTH, SOUTH),  # descending latitude
    longitude=slice(WEST, EAST)    # ascending longitude
)

print("\nERA5 subset loaded with shapes:")
for var in era5_sub.data_vars:
    print(f"{var}: {era5_sub[var].shape}")

# 👉 FIX: Select a single time slice (static routing)
print("\nSelecting first time-step for ERA5...")
era5_fixed = era5_sub.isel(valid_time=0)

# -------------------------------------------------------
# LOAD HYCOM DATA
# -------------------------------------------------------

print("\nLoading HYCOM dataset...")
hycom = xr.open_dataset(HYCOM_FILE)

print("\nHYCOM variables found:")
print(list(hycom.variables))

# Select surface layer if depth exists
if "depth" in hycom.dims:
    hycom = hycom.sel(depth=0)

# Subset HYCOM
hycom_sub = hycom.sel(
    lat=slice(SOUTH, NORTH),
    lon=slice(WEST, EAST)
)

print("\nHYCOM subset loaded with shapes:")
for var in hycom_sub.data_vars:
    print(f"{var}: {hycom_sub[var].shape}")

# -------------------------------------------------------
# ENVIRONMENT INTERPOLATION FUNCTION
# -------------------------------------------------------

def get_environment(lat, lon):
    """
    Interpolate ERA5 + HYCOM at a given point.
    Used in GA and fuel model.
    """

    # ERA5 (single time)
    u10 = float(era5_fixed['u10'].sel(latitude=lat, longitude=lon, method='nearest'))
    v10 = float(era5_fixed['v10'].sel(latitude=lat, longitude=lon, method='nearest'))
    swh = float(era5_fixed['swh'].sel(latitude=lat, longitude=lon, method='nearest'))
    mwd = float(era5_fixed['mwd'].sel(latitude=lat, longitude=lon, method='nearest'))
    mwp = float(era5_fixed['mwp'].sel(latitude=lat, longitude=lon, method='nearest'))

    # HYCOM
    u_current = float(hycom_sub['water_u'].sel(lat=lat, lon=lon, method='nearest'))
    v_current = float(hycom_sub['water_v'].sel(lat=lat, lon=lon, method='nearest'))

    return {
        "wind_u": u10,
        "wind_v": v10,
        "wave_height": swh,
        "wave_dir": mwd,
        "wave_period": mwp,
        "current_u": u_current,
        "current_v": v_current
    }



test_lat = 12.5
test_lon = 74.5

print("\nTesting interpolation at sample point:", test_lat, test_lon)
env = get_environment(test_lat, test_lon)
print(env)

print("\nPreprocessing COMPLETE. Data is ready for fuel model + GA.")
# era5.to_netcdf("data/era5_merged.nc")
print("##")

