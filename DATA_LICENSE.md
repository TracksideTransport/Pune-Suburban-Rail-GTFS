# Data licensing

The **code** in `scripts/` is MIT (see `LICENSE`). The **data** is not MIT.

| Path | Derived from | Licence / terms |
|---|---|---|
| `data/osm/*.json` | OpenStreetMap via Overpass API (read-only) | **ODbL 1.0**: (c) OpenStreetMap contributors |
| `data/stations.csv` (OSM node ids), `data/osm_chainage.csv`, `data/shape_pune_lonavala.csv`, `gtfs/shapes.txt`, `data/fares/pair_fares.csv`, stop coordinates in `gtfs/stops.txt` | Extracted or computed from OpenStreetMap (station positions, track geometry) | **ODbL 1.0** (Derived Database): (c) OpenStreetMap contributors |
| `data/fares/suburban_fare_table_2025-12-26.csv`, `docs/fares.md` | Railway Board revised Passenger Fare Table w.e.f. 26.12.2025 (enclosure to Commercial Circular 24 of 2025), transcribed from a CommercialPedia-hosted scan | Government of India tariff facts, transcribed; cited, not an official copy; may contain transcription errors |
| Station names and codes in `data/stations.csv` | English Wikipedia "Pune Suburban Railway", revision 1386361377 (2026-11-18), checked against OSM `ref` tags | **CC BY-SA 4.0**: Wikipedia contributors (only names and codes, which are facts; no prose copied) |
| `data/timetables/*.csv`, `data/timetables/SOURCES.md` | Central Railway "Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026" (Central Railway portal, two PDFs, retrieved 28 Nov 2026) | Facts from an official public timetable, cited; not an official copy; the PDFs are not stored here |
| `gtfs/` and `release/*.zip` as a whole | All of the above | **ODbL 1.0** as a database (it contains OSM-derived stop locations), with the attributions in `attributions.txt` |

## Community-generated, unofficial

The whole feed and every derived file here is **community-generated and community-maintained**. It is not produced, endorsed or verified by, and not affiliated with, Indian Railways, the Railway Board or Central Railway, and it is not an official copy of their time table. Central Railway and the Railway Board are credited as the **sources** of the timetable and tariff facts (see the table above, `attributions.txt` and `gtfs/attributions.txt`). That credit does not mean they authored or endorse this feed. Corrections are made through GitHub issues and pull requests.

## Share-alike (ODbL): what it means for users of this feed

Stop coordinates and the OSM-derived fare bands are a **Derived Database** of OpenStreetMap. If you publicly use or redistribute this feed, or a database derived from it, you must:

1. keep the attribution "(c) OpenStreetMap contributors, ODbL 1.0" (it is in `gtfs/attributions.txt` and `attributions.txt`), and
2. offer the derived database (or the changes, or a way to recreate it) under ODbL 1.0.

Produced Works (a rendered map, a trip planner's results) only need attribution. See https://www.openstreetmap.org/copyright.

## No OpenStreetMap edits

This project only **reads** OpenStreetMap. It makes no edits, imports or automated changes to OSM. The GTFS files contain no OSM identifiers or links; `data/stations.csv` keeps OSM node ids only so that `scripts/build_gtfs.py` can reproduce the coordinates.
