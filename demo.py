import xarray as xr

ds = xr.open_dataset(r"C:\Nextgen\ship1\Data\era5_merged.nc")
print(ds)
df = ds.to_dataframe().reset_index()
print(df.head())
