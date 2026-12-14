# SNA Multi-Station Dataset - Provenance and Cleaning Notes

## 1. Source
- Dataset: NOAA NCEI Global Historical Climatology Network hourly (GHCNh)
- Official product page: https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly
- Station list: ghcnh-station-list.txt (GHCNh doc folder)
- Data access: https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/<YYYY>/psv/GHCNh_<station>_<YYYY>.psv
- Analysis year: 2024 (leap year, 8,784 hourly slots per station)
- Number of stations: 12
- Region: South India (peninsular), latitudes ~8.5 N to 17.2 N, longitudes ~73.8 E to 80.2 E

## 2. Stations (verified against GHCNh station list + downloaded observations)
- INI0000VOAR | ARKONAM | lat 13.0712 | lon 79.6912 | elev 80.8 m | 4094 raw obs
- INI0000VOBL | BANGALURU INTL AIRPORT | lat 13.2 | lon 77.7 | elev 915.0 m | 17398 raw obs
- INI0000VOCI | COCHIN INTL | lat 10.152 | lon 76.4019 | elev 9.1 m | 16374 raw obs
- INI0000VOCL | CALICUT | lat 11.1368 | lon 75.9553 | elev 104.2 m | 17485 raw obs
- INI0000VOGO | GOA INTL | lat 15.3808 | lon 73.8314 | elev 56.1 m | 10659 raw obs
- INI0000VOHS | HYDERABAD INTL AIRPORT | lat 17.2333 | lon 78.4167 | elev 617.0 m | 16265 raw obs
- INI0000VOMM | CHENNAI INTL | lat 12.9944 | lon 80.1805 | elev 15.8 m | 17397 raw obs
- INI0000VOMY | MYSORE | lat 12.3 | lon 76.7 | elev 767.0 m | 7614 raw obs
- INI0000VOSM | SALEM | lat 11.7833 | lon 78.0656 | elev 307.2 m | 5734 raw obs
- INI0000VOTK | TUTLCORIN | lat 8.7167 | lon 78.0333 | elev 25.9 m | 6677 raw obs
- INI0000VOTP | TIRUPATI | lat 13.6325 | lon 79.5433 | elev 106.7 m | 10229 raw obs
- INI0000VOTV | THIRUVANANTHAPURAM INTL | lat 8.4821 | lon 76.9201 | elev 4.6 m | 17525 raw obs

## 3. Variables retained
- temp: air temperature (2 m), degrees Celsius
- rhum: relative humidity, percent. May be directly measured or *derived*
  from air temperature and dew point (Measurement_Code 'D'). Derived count is reported.
- pressure_altimeter_hpa: pressure reduced to mean sea level, hPa / millibars,
  read from the GHCNh `altimeter` column. NOT `station_level_pressure` or
  `sea_level_pressure` (both are empty for Indian GHCNh stations).

## 4. Reporting frequency
- Stations report at sub-hourly offsets (e.g. :00, :30, :48). Each station-hour bin
  aggregates all observations falling within that clock hour.
- Observation counts per variable per station-hour are preserved (temp_obs_count,
  rhum_obs_count, pressure_obs_count).

## 5. Hourly aggregation method
- Each observation timestamp is floored to the hour to form station-hour bins.
- For each station-hour, temperature, relative humidity and pressure are aggregated
  as the *mean* of valid (non-screened, non-missing) observations within that hour.
- The mean is used (rather than only the :00 observation) so that stations reporting
  at :30 or other offsets still contribute; temperature and pressure vary smoothly within
  an hour, so the mean is representative of the hour.
- No missing observations are fabricated and no forward filling is applied.
- A station-hour is counted as having a variable only if at least one valid
  observation exists for that variable in that hour.

## 6. Quality control and cleaning decisions
- Missing sentinel: NOAA uses -9999 for missing numeric values; these are converted to NaN.
- Plausibility range checks (wide instrument envelope, consistent with the existing
  SkyGuard AI src/config.py PLAUSIBILITY_LIMITS):
  - temperature: [-40.0, 55.0]
  - relative_humidity: [0.0, 100.0]
  - altimeter: [870.0, 1085.0]
- Values failing range checks are screened to NaN and counted (range_fail).
- QC-code screening: observations whose GHCNh quality code indicates a suspect or
  erroneous value are screened to NaN and counted (qc_screened). Screened general codes:
  ['2', '3', '7', 'c', 'm', 'n', 'o', 'r', 's', 't', 'u', 'x']
- Raw values are never silently discarded: missing and screened values are recorded
  in the QC summary and missing-data report; the cleaned dataset uses screened values.
- Relative humidity derived from temperature+dew point (Measurement_Code 'D') is retained
  and counted separately (rhum_derived_count); it is not rejected solely for being derived.
- Duplicate timestamps and missing timestamps are counted per station, not removed.

## 7. Final dataset dimensions
- Rows: 81864
- Stations: 12
- Time range: 2024-01-01 00:00:00+00:00 to 2024-12-31 23:00:00+00:00 (UTC)
- Total temperature observations (sum of obs counts): 147357
- Total relative-humidity observations: 147365
- Total pressure observations: 147284

## 8. Output files
- data/sna/raw/: original GHCNh station-year PSV files
- data/sna/metadata/station_metadata.csv: station inventory
- data/sna/cleaned/skyguard_sna_hourly_2024.csv: cleaned multi-station hourly data
- outputs/sna/data_quality/per_station_coverage.csv
- outputs/sna/data_quality/missing_data_report.csv
- outputs/sna/data_quality/qc_summary.csv
- outputs/sna/data_quality/dataset_provenance.md (this file)

## 9. Protection statement
- No existing SkyGuard AI file (dataset, algorithms, outputs, backend,
  React components, CSS, documentation, or tests) was modified.
- All new work is isolated to data/sna/, src/sna/, tests/ and outputs/sna/.