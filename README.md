# Pune-Suburban-Rail-GTFS

> **UNOFFICIAL.** This project is not produced, endorsed, verified or supported by Indian Railways, the Railway Board, Central Railway, CRIS or IRCTC. Fares may be wrong or out of date. **Always confirm fares on official channels (station counter, ATVM, RailOne) before buying a ticket.**

A community GTFS feed for the **Pune Suburban Railway** (Central Railway EMU locals, Pune Junction - Lonavala, with the Pune - Talegaon and Shivajinagar short workings on the same line) with **GTFS Fares v2** fares. It is modelled on [Indian-Railways-GTFS](https://github.com/TracksideTransport/Indian-Railways-GTFS) and keeps the same structure. It does not scrape NTES, IRCTC or RailRadar, uses no unofficial APIs, and **publishes only fares that can be read from the official Railway Board fare table** (no estimates, no fitted or model-derived fares).

## Status of feed version `ps-20261128`: v1 = stops, route and fares, **no timetable**

| Item | State |
|---|---|
| Stations | **17** (`PUNE` `SVJR` `KK` `DAPD` `KSWD` `PMP` `CCH` `AKRD` `DEHR` `BGWI` `GRWD` `TGN` `VDN` `KNHE` `KMST` `MVL` `LNL`). Names and codes from Wikipedia ([rev 1386361377](https://en.wikipedia.org/w/index.php?oldid=1386361377), 18 Nov 2026), matching the OSM `ref` tags. Coordinates from OpenStreetMap (OSM base 28 Nov 2026 22:57 UTC). Khandala (`KDL`) is on the Mumbai ghat line and not served by the locals, so it is left out. |
| Route | `PUNE_LNL` Pune Junction - Lonavala, one network `pune_suburban` |
| Fares | **Second Class adult**: 125 station pairs, both directions (250 `fare_leg_rules`), 3 `fare_products` (`SUB_2ND_5`, `SUB_2ND_10`, `SUB_2ND_15`). Details: [`docs/fares.md`](docs/fares.md) |
| Timetable (`trips.txt`, `stop_times.txt`, `calendar.txt`) | **Empty (header only)**, see Gaps |
| Shapes | Not published (no trips to attach them to) |
| Validation | MobilityData gtfs-validator **8.0.1**, `--country_code in`: **0 errors**, 1 warning type (`stop_without_stop_time`, 17 notices: stops that no trip serves yet). Report in `release/validation/`. |

- **Feed:** `release/pune-suburban-rail-gtfs.zip`, unzipped copy in `gtfs/`.
- **Calendar dates in `feed_info.txt`:** 28 Nov 2026 - 27 Nov 2027 (applies to fares; no services are defined).

## GTFS Fares v2 model

- `areas.txt` / `stop_areas.txt`: one area per station (same id as the `stop_id`).
- `fare_leg_rules.txt`: one rule per ordered station pair, `network_id` `pune_suburban`, pointing at a fare product.
- `rider_categories.txt`: `adult` (default). `fare_products.txt`: one product per fare amount, with `rider_category_id` `adult`.
- Charged distance: the Second Class fare is set by the distance slab. The fare table is in `data/fares/suburban_fare_table_2025-12-26.csv`, and for each pair the slab band is in `data/fares/second_class_pairs.csv` (`charged_km_band_min`/`max`). GTFS has no standard field for tariff distance, so it is documented, not encoded.

### Fare source

Railway Board Commercial Circular 24 of 2025 (25 Dec 2025), enclosure *Basic fare of ORDINARY SERVICES w.e.f 26.12.2025* (suburban Second Class, minimum chargeable fare). Suburban single-journey fares were unchanged by that revision ([PIB PRID 2208532](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2208532), 25 Dec 2025). Full method, the 11 pairs left out, and what is not published: [`docs/fares.md`](docs/fares.md). The Railway Board and zonal sites refuse connections from the build host and the Wayback Machine has no copy, so the table was read from the CommercialPedia-hosted scan of the circular.

## Gaps and why

1. **No timetable.** No lawful, *current* machine-readable source was found:
   - Central Railway's own timetable pages and the Railway Board site are unreachable from the build host (connection refused / 504) and not in the Wayback Machine.
   - The Open Government Data "Indian Railways Train Time Table" (data.gov.in, NDSAP) was unreachable (HTTP 500/503) and was last updated in 2018.
   - Wikipedia's [Pune Suburban Railway](https://en.wikipedia.org/wiki/Pune_Suburban_Railway) (CC BY-SA 4.0) has a table of origin and destination times only: no intermediate times, no running days, and it uses older `99xxx` train numbers, while a 2023 news report cites `01565` for a Lonavala-Pune local.
   - Third-party timetable sites are derived from NTES/CRIS data and carry no reuse licence. Nothing was copied from them.
2. **First Class fares** are not published: the table gives a basic fare only, not the rounded amount sold ([`docs/fares.md`](docs/fares.md)).
3. **11 of 136 station pairs** have no fare because the charged distance is not known precisely enough to pick a Second Class slab ([`data/fares/unpublished_pairs.csv`](data/fares/unpublished_pairs.csv)).
4. **Pune - Daund - Baramati DEMUs** are ordinary (non-suburban) passenger services; they are not in v1.
5. No child, season-ticket, concession or quota fares.

## Rebuild

Needs Python 3.10+ (standard library only) and Java 17+ for validation.

```sh
make osm        # read-only Overpass download into data/osm/ (skips existing files)
make all        # distances -> fares -> gtfs
make validate VALIDATOR=/path/to/gtfs-validator-8.0.1-cli.jar
```

`scripts/fetch_osm.py` (OSM download), `scripts/build_distances.py` (track distance of each station along the OSM main line), `scripts/build_fares.py` (published and unpublished pairs; `DIST_TOL_KM`, default 1.5), `scripts/build_gtfs.py` (feed and zip). If a timetable source is added, put `trips.csv`, `stop_times.csv` and `calendar.csv` in `data/timetables/` and `build_gtfs.py` will include them.

## Licensing and attribution

- **Code** (`scripts/`): MIT, see `LICENSE`.
- **Data**: see `DATA_LICENSE.md`. The feed as a whole is **ODbL 1.0** because it contains OpenStreetMap-derived stop locations: (c) OpenStreetMap contributors. Wikipedia contributors (CC BY-SA 4.0) for station names and codes. Government circulars and press releases are cited as sources of fact.
- Attribution is in `gtfs/feed_info.txt`, `gtfs/attributions.txt` and `attributions.txt`.
- **This project never edits OpenStreetMap.** All OSM access is read-only.
