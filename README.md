# Pune-Suburban-Rail-GTFS

[![Validate GTFS](https://github.com/TracksideTransport/Pune-Suburban-Rail-GTFS/actions/workflows/validate.yml/badge.svg)](https://github.com/TracksideTransport/Pune-Suburban-Rail-GTFS/actions/workflows/validate.yml)

> **COMMUNITY-GENERATED AND COMMUNITY-MAINTAINED. UNOFFICIAL.** This feed is compiled and maintained by volunteers. It is not produced, endorsed, verified or supported by, and not affiliated with, Indian Railways, the Railway Board, Central Railway, CRIS or IRCTC. Times come from Central Railway's public time table, and fares are computed from the official fare table, so either may be wrong or out of date. **Always check times and fares on official channels (station counter, ATVM, RailOne) before you buy a ticket.**

## Community notes

- **Who maintains this:** the community, through GitHub. There is no official owner. Corrections are welcome: open an [issue](https://github.com/TracksideTransport/Pune-Suburban-Rail-GTFS/issues) or send a pull request.
- **Timetable corrections:** give the train number, station, date and what differs. If you can, cite a newer official Central Railway time table. Fixes go into the scripts and `data/`, then the feed is rebuilt and re-validated (`make all`, `make validate`; 0 errors required).
- **Fares in this feed:** every ordered pair of the 17 stations (272 pairs) is priced in **Second Class** and **First Class**, for adult single journeys only. There are 10 `fare_products` (one per class and amount). Child, season and concession fares are not included.
- **How fares are worked out:** the fare for each pair is computed from the official Railway Board fare table (TAG 2026 and Commercial Circular 24/2025). Second Class is the table's minimum chargeable fare. First Class is the basic fare plus 5% GST, rounded up to the next Rs 5. The distance used is the OpenStreetMap track distance plus 0.3 km, rounded. No fare has been read off a ticket.
- **Unconfirmed parts:** 64 of 272 pairs are near a slab edge and could be one slab off. These are flagged in `near_slab_edge` in `data/fares/pair_fares.csv`. **First Class is unconfirmed:** no official or press figure for a Pune First Class fare was found. Second Class from Pune Junction matches a third-party listing. Details: [`docs/fares.md`](docs/fares.md).
- **Fare corrections from real tickets are very welcome**, First Class most of all. Open an issue with the stations, the class, the fare paid and the date, plus a photo or a RailOne screenshot if you can.

A community GTFS feed for the **Pune Suburban Railway** (Central Railway EMU locals, Pune Junction - Lonavala, with the Pune - Talegaon and Shivajinagar short workings on the same line) with **GTFS Fares v2** computed fares (Second and First Class). It is modelled on [Indian-Railways-GTFS](https://github.com/TracksideTransport/Indian-Railways-GTFS) and keeps the same structure. It does not scrape NTES, IRCTC, RailRadar or other third-party timetable sites and uses no unofficial APIs. The timetable comes from the Central Railway portal and the fares are computed from the official Railway Board fare table.

## Status of feed version `ps-20261128.5`: stops, route, **timetable**, shapes and computed fares

| Item | State |
|---|---|
| Stations | **17** (`PUNE` `SVJR` `KK` `DAPD` `KSWD` `PMP` `CCH` `AKRD` `DEHR` `BGWI` `GRWD` `TGN` `VDN` `KNHE` `KMST` `MVL` `LNL`). Names and codes from Wikipedia ([rev 1386361377](https://en.wikipedia.org/w/index.php?oldid=1386361377), 18 Nov 2026), matching the OSM `ref` tags. Coordinates from OpenStreetMap (OSM base 28 Nov 2026 22:57 UTC). Khandala (`KDL`) is on the Mumbai ghat line and not served by the locals, so it is left out. |
| Route | `PUNE_LNL` Pune Junction - Lonavala, one network `pune_suburban` |
| Fares | **Second and First Class, adult single journey, every station pair**: 272 directed pairs, 10 fare amounts (`sj_second_5`/`10`/`15`, `sj_first_25`/`35`/`55`/`80`/`85`/`90`/`95`), each sold as a paper ticket or in the RailOne app at the same price = 20 `fare_products` rows, 544 `fare_leg_rules`, 2 `fare_media`, 1 network, 1 `fare_leg_join_rules` row. Computed, see [`docs/fares.md`](docs/fares.md) |
| Timetable | **42 trips** (21 each way), 652 stop times, from the official Central Railway "Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026". By origin and terminus: Pune Junction - Lonavala 21, Shivajinagar - Lonavala 13, Pune Junction - Talegaon 7, Shivajinagar - Talegaon 1; two down trains (`99821`, `99831`) run through some stations. Every train is published as running **daily** (the sheet gives no running days). Details: [`data/timetables/SOURCES.md`](data/timetables/SOURCES.md) |
| Shapes | 2 (`shp_up`, `shp_down`): the OSM main-line track between Pune Junction and Lonavala, 486 points, 63.9 km |
| Validation | MobilityData gtfs-validator **8.0.1**, `--country_code in`: **0 errors, 0 warnings, 0 infos**. Report in `release/validation/`. |

- **Feed:** `release/pune-suburban-rail-gtfs.zip`, unzipped copy in `gtfs/`.
- **Calendar:** 28 Nov 2026 - 27 Nov 2027. The timetable is the one in force from 1 Jan 2026; later revisions, cancellations and special trains are **not** modelled.

## GTFS Fares v2 model

Same structure as [Mumbai-Suburban-Rail-GTFS](https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS):

- `areas.txt` / `stop_areas.txt`: one area per station (same id as the `stop_id`).
- `networks.txt` / `route_networks.txt`: network `pune_suburban` contains route `PUNE_LNL` (so `routes.txt` has no `network_id`).
- `fare_leg_rules.txt`: one rule per ordered station pair and class, `network_id` `pune_suburban`, pointing at a fare product.
- `fare_media.txt`: `paper_ticket` (booking office / ATVM journey ticket) and `railone_app` (RailOne app unreserved ticket, type 4). RailOne replaced the former UTS on Mobile app on 1 March 2026, so `uts_app` no longer exists. Every fare product is offered on both media at the same price (as Mumbai models it).
- `rider_categories.txt`: `adult` (default). `fare_products.txt`: one product per class and amount and medium, with `rider_category_id` `adult`.
- `fare_leg_join_rules.txt`: consecutive legs on `pune_suburban` are one effective leg, so a journey that changes between short-working and through trains (for example a Shivajinagar or Talegaon short, then a Lonavala train) is priced as one end-to-end ticket from the first boarding to the last alighting station. This is the approach Mumbai uses; no `fare_transfer_rules` are defined, because those add a second fare on top of the first.
- Charged distance: the fare is set by the distance slab. The fare table is in `data/fares/suburban_fare_table_2025-12-26.csv`; each pair's OSM distance, chargeable km and fares are in `data/fares/pair_fares.csv`. GTFS has no standard field for tariff distance, so it is documented, not encoded.

### Fare source

Railway Board *Coaching Tariff* (TAG 2026) table **"Basic fare of ORDINARY SERVICES w.e.f 01.07.2025"**, and the same table in the enclosure to Commercial Circular 24 of 2025 (w.e.f. 26.12.2025); the suburban columns are identical, and Circular 24 / [PIB PRID 2208532](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2208532) state that suburban single-journey fares did not change on 26 Dec 2025. Suburban Second Class, "Minimum chargeable fare" column. Full method, the 11 pairs left out, and what is not published: [`docs/fares.md`](docs/fares.md).

**Fares are computed, not observed**, with the same method as the Mumbai feed: the official table value for the pair's chargeable distance (OSM track km + 0.3, rounded). Second Class is the table's minimum chargeable fare; First Class is the basic fare plus 5% GST, rounded up to the next Rs 5 (no MUTP in Pune). 64 of 272 directed pairs are near a slab edge and flagged in `data/fares/pair_fares.csv`. Second Class from Pune Junction agrees with a third-party listing at all 16 stations; **no Pune First Class figure from an official or press source was found**, so First Class rests on the rule. No fare has been checked against a ticket sold by Indian Railways. Details: [`docs/fares.md`](docs/fares.md).

## Gaps and why

1. **Running days.** The official sheet shows none, so all trains are published as daily. If Central Railway publishes day restrictions (for example reduced Sunday service), add them to `data/timetables/calendar.csv` and `trips.csv`.
2. **First Class amounts are unconfirmed**: computed with the Mumbai method (basic fare + 5% GST, rounded up to Rs 5), but no Pune First Class ticket or official Pune figure was available to check them against.
3. **Chargeable distances are estimates** (OSM + 0.3 km); 64 directed pairs are flagged as near a slab edge and may differ from the ticket by one slab.
4. **Pune - Daund - Baramati DEMUs** are ordinary (non-suburban) passenger services and are not in the feed. They are not on the Central Railway suburban time table page.
5. No child, season-ticket, concession or quota fares. Khandala is not served by the locals and is not in the feed.

## Rebuild

Needs Python 3.10+ (standard library only) and Java 17+ for validation.

```sh
make osm        # read-only Overpass download into data/osm/ (skips existing files)
make all        # distances -> fares -> gtfs
make validate VALIDATOR=/path/to/gtfs-validator-8.0.1-cli.jar
```

`scripts/fetch_osm.py` (OSM download), `scripts/build_distances.py` (track distance of each station along the OSM main line), `scripts/compute_pair_fares.py` (all pairs, both classes, `pair_fares.csv`), `scripts/build_gtfs.py` (feed and zip). Timetable: `scripts/parse_cr_timetable.py` (PDF cell coordinates to CSV) and `scripts/build_timetable.py` (checks, then `trips.csv`, `stop_times.csv`, `calendar.csv`); `build_distances.py` also writes the shape polyline. Order: `make osm`, `make distances`, `make fares`, then `make gtfs`.

## Licensing and attribution

- **Code** (`scripts/`): MIT, see `LICENSE`.
- **Data**: see `DATA_LICENSE.md`. The feed as a whole is **ODbL 1.0** because it contains OpenStreetMap-derived stop locations: (c) OpenStreetMap contributors. Wikipedia contributors (CC BY-SA 4.0) for station names and codes. The Central Railway time table, Railway Board fare table, circulars and press releases are cited as sources of fact.
- Attribution is in `gtfs/attributions.txt` and `attributions.txt`. The feed is community-generated and unofficial (see the note at the top).
- **This project never edits OpenStreetMap.** All OSM access is read-only.
