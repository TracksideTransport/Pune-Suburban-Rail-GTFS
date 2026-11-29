# Pune-Suburban-Rail-GTFS

> **UNOFFICIAL.** This project is not produced, endorsed, verified or supported by Indian Railways, the Railway Board, Central Railway, CRIS or IRCTC. Fares may be wrong or out of date. **Always confirm times and fares on official channels (station counter, ATVM, RailOne) before buying a ticket.**

A community GTFS feed for the **Pune Suburban Railway** (Central Railway EMU locals, Pune Junction - Lonavala, with the Pune - Talegaon and Shivajinagar short workings on the same line) with **GTFS Fares v2** fares. It is modelled on [Indian-Railways-GTFS](https://github.com/TracksideTransport/Indian-Railways-GTFS) and keeps the same structure. It does not scrape NTES, IRCTC, RailRadar or other third-party timetable sites and uses no unofficial APIs. The timetable comes from the Central Railway portal and the fares are computed from the official Railway Board fare table.

## Status of feed version `ps-20261128.2`: stops, route, **timetable**, shapes and Second Class fares

| Item | State |
|---|---|
| Stations | **17** (`PUNE` `SVJR` `KK` `DAPD` `KSWD` `PMP` `CCH` `AKRD` `DEHR` `BGWI` `GRWD` `TGN` `VDN` `KNHE` `KMST` `MVL` `LNL`). Names and codes from Wikipedia ([rev 1386361377](https://en.wikipedia.org/w/index.php?oldid=1386361377), 18 Nov 2026), matching the OSM `ref` tags. Coordinates from OpenStreetMap (OSM base 28 Nov 2026 22:57 UTC). Khandala (`KDL`) is on the Mumbai ghat line and not served by the locals, so it is left out. |
| Route | `PUNE_LNL` Pune Junction - Lonavala, one network `pune_suburban` |
| Fares | **Second Class adult**: 125 station pairs, both directions (250 `fare_leg_rules`), 3 `fare_products` (`SUB_2ND_5`, `SUB_2ND_10`, `SUB_2ND_15`). Details: [`docs/fares.md`](docs/fares.md) |
| Timetable | **42 trips** (21 each way), 652 stop times, from the official Central Railway "Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026". By origin and terminus: Pune Junction - Lonavala 21, Shivajinagar - Lonavala 13, Pune Junction - Talegaon 7, Shivajinagar - Talegaon 1; two down trains (`99821`, `99831`) run through some stations. Every train is published as running **daily** (the sheet gives no running days). Details: [`data/timetables/SOURCES.md`](data/timetables/SOURCES.md) |
| Shapes | 2 (`shp_up`, `shp_down`): the OSM main-line track between Pune Junction and Lonavala, 486 points, 63.9 km |
| Validation | MobilityData gtfs-validator **8.0.1**, `--country_code in`: **0 errors, 0 warnings, 0 infos**. Report in `release/validation/`. |

- **Feed:** `release/pune-suburban-rail-gtfs.zip`, unzipped copy in `gtfs/`.
- **Calendar:** 28 Nov 2026 - 27 Nov 2027. The timetable is the one in force from 1 Jan 2026; later revisions, cancellations and special trains are **not** modelled.

## GTFS Fares v2 model

- `areas.txt` / `stop_areas.txt`: one area per station (same id as the `stop_id`).
- `fare_leg_rules.txt`: one rule per ordered station pair, `network_id` `pune_suburban`, pointing at a fare product.
- `rider_categories.txt`: `adult` (default). `fare_products.txt`: one product per fare amount, with `rider_category_id` `adult`.
- Charged distance: the Second Class fare is set by the distance slab. The fare table is in `data/fares/suburban_fare_table_2025-12-26.csv`, and for each pair the slab band is in `data/fares/second_class_pairs.csv` (`charged_km_band_min`/`max`). GTFS has no standard field for tariff distance, so it is documented, not encoded.

### Fare source

Railway Board *Coaching Tariff* (TAG 2026) table **"Basic fare of ORDINARY SERVICES w.e.f 01.07.2025"**, and the same table in the enclosure to Commercial Circular 24 of 2025 (w.e.f. 26.12.2025); the suburban columns are identical, and Circular 24 / [PIB PRID 2208532](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2208532) state that suburban single-journey fares did not change on 26 Dec 2025. Suburban Second Class, "Minimum chargeable fare" column. Full method, the 11 pairs left out, and what is not published: [`docs/fares.md`](docs/fares.md).

**Fares are computed, not observed.** Each fare is the official table value for the distance slab of the pair; the pair's distance is the OSM track distance (the tariff distance is not published) and a pair is published only when its fare does not change within +/-1.5 km of that distance. No fare has been checked against a ticket sold by Indian Railways.

## Gaps and why

1. **Running days.** The official sheet shows none, so all trains are published as daily. If Central Railway publishes day restrictions (for example reduced Sunday service), add them to `data/timetables/calendar.csv` and `trips.csv`.
2. **First Class fares are not published.** The official table gives only a *basic* fare for suburban First Class (no "minimum chargeable" column as for Second Class), and the amount sold can differ from it: for example Mumbai First Class single tickets were reported at Rs 85 for CSMT-Thane (31-35 km slab, basic Rs 72) in 2022. Without the official rounding or surcharge rule a computed Pune amount could be wrong. The basic-fare slabs are kept in `data/fares/suburban_fare_table_2025-12-26.csv`. See [`docs/fares.md`](docs/fares.md).
3. **11 of 136 station pairs** have no fare because the tariff distance is not known precisely enough to pick a Second Class slab ([`data/fares/unpublished_pairs.csv`](data/fares/unpublished_pairs.csv)).
4. **Pune - Daund - Baramati DEMUs** are ordinary (non-suburban) passenger services and are not in the feed. They are not on the Central Railway suburban time table page.
5. No child, season-ticket, concession or quota fares. Khandala is not served by the locals and is not in the feed.

## Rebuild

Needs Python 3.10+ (standard library only) and Java 17+ for validation.

```sh
make osm        # read-only Overpass download into data/osm/ (skips existing files)
make all        # distances -> fares -> gtfs
make validate VALIDATOR=/path/to/gtfs-validator-8.0.1-cli.jar
```

`scripts/fetch_osm.py` (OSM download), `scripts/build_distances.py` (track distance of each station along the OSM main line), `scripts/build_fares.py` (published and unpublished pairs; `DIST_TOL_KM`, default 1.5), `scripts/build_gtfs.py` (feed and zip). Timetable: `scripts/parse_cr_timetable.py` (PDF cell coordinates to CSV) and `scripts/build_timetable.py` (checks, then `trips.csv`, `stop_times.csv`, `calendar.csv`); `build_distances.py` also writes the shape polyline. Order: `make osm`, `make distances`, `make fares`, then `make gtfs`.

## Licensing and attribution

- **Code** (`scripts/`): MIT, see `LICENSE`.
- **Data**: see `DATA_LICENSE.md`. The feed as a whole is **ODbL 1.0** because it contains OpenStreetMap-derived stop locations: (c) OpenStreetMap contributors. Wikipedia contributors (CC BY-SA 4.0) for station names and codes. The Central Railway time table, Railway Board fare table, circulars and press releases are cited as sources of fact.
- Attribution is in `gtfs/feed_info.txt`, `gtfs/attributions.txt` and `attributions.txt`.
- **This project never edits OpenStreetMap.** All OSM access is read-only.
