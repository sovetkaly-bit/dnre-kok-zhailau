"""Convert the neuralhydrology hourly NetCDF test file to the CSV layout of validate_real.py.
Usage: python to_csv.py usgs-streamflow-nldas_hourly.nc series.csv   (needs xarray and h5py or netCDF4)"""
import csv, math, sys
import xarray as xr

def check_approved(flag, basin, time):
    """every part of a combined USGS quality code must start with A (approved)"""
    if not all(part.strip().startswith('A') for part in flag.split('/')):
        raise ValueError('value without approved quality code: %s %s %r' % (basin, time, flag))

def main(src, dst):
    data = xr.open_dataset(src)
    times = [str(t)[:19] for t in data['date'].values]
    with open(dst, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['basin', 'time', 'q'])
        for basin in data['basin'].values:
            values = data['qobs_mm_per_hour'].sel(basin=basin).values
            flags = data['qualifiers'].sel(basin=basin).values
            for i, (t, v) in enumerate(zip(times, values)):
                v = float(v)
                if not (math.isnan(v) or v < 0):
                    check_approved(str(flags[i]), basin, t)
                w.writerow([str(basin), t, '' if math.isnan(v) or v < 0 else repr(v)])

if __name__ == '__main__':
    main(*sys.argv[1:])
