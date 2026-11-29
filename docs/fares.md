# How the Pune suburban fares are computed

> **UNOFFICIAL.** Fares are computed from the official Railway Board tariff; they are not an official fare list. Confirm at the booking office, an ATVM or the RailOne app before travelling.

The feed prices **every ordered pair of the 17 stations** (272 directed pairs, 63.9 km at most) for adult single journeys in **Second Class** and **First Class**. The method is the one used by [Mumbai-Suburban-Rail-GTFS](https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS/blob/main/docs/fare_method.md), without Mumbai's MUTP and CIDCO surcharges. Fare amounts are what the tariff charges for the pair's chargeable distance; the only estimated input is that **chargeable distance**.

## 1. Tariff (official)

| Class | Single-journey fare |
|---|---|
| Second | the table's **Minimum chargeable fare** for the distance slab (no surcharge: MUTP, CC 77/2012, applies only to Mumbai) |
| First | `ceil5(basic fare x 1.05)`: basic fare of the slab plus 5% GST, rounded **up** to the next Rs 5 |

- **Basic fares:** Railway Board *Coaching Tariff* (TAG 2026) "Basic fare of ORDINARY SERVICES w.e.f 01.07.2025" (<https://rb.indianrailways.gov.in/uploads/directorate/coaching/TAG_2026/Fares.pdf>, sha256 `ff46c8ffd503b07cc8e0248f062f4482ba1b25e78f109bd2483e03ad7bd14134`) and the same table in the enclosure to Commercial Circular 24 of 2025 (w.e.f. 26.12.2025). The suburban columns are identical in both, and [PIB PRID 2208532](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2208532) states that suburban single-journey fares did not change on 26 Dec 2025. Slabs 1-80 km are in `data/fares/suburban_fare_table_2025-12-26.csv` and were compared programmatically with the TAG text: no differences. (They were first read from the [CommercialPedia scan](https://pdfs.commercialpedia.in/downloads/railway-letters/2025-commercial-circular-24-passenger-basic-fare-rationalization.pdf), page 5.)
- **Rounding:** Coaching Tariff Explanatory Notes para 5: 5.1 all classes except second suburban round up to the next Rs 5; 5.2 second suburban: last digit 1 or 6 rounds down, 2-4 to 5, 7-9 to 10 (as cited in the Mumbai repository, which read them from <https://rb.indianrailways.gov.in/uploads/directorate/Explanatory_Note_and_FareTable.pdf>). `scripts/compute_pair_fares.py` asserts that the table's own minimum chargeable fare equals the Note 5.2 rounding of its basic fare for every slab.
- **GST:** 5% on First Class, none on Second Class (as in the Mumbai method; Commercial Circular 11/2022 says GST applies "as applicable").
- No reservation fee, superfast charge or other surcharge applies to suburban tickets (Circular 24 of 2025, "Other charges").

| Slab (km) | 1-10 | 11-15 | 16-25 | 26-35 | 36-45 | 46-50 | 51-55 | 56-60 | 61-65 | 66-70 |
|---|---|---|---|---|---|---|---|---|---|---|
| First class basic fare | 23 | 32 | 50 | 72 | 77 | 81 | 85 | 89 | 90 | 94 |
| First class fare (x 1.05, up to Rs 5) | 25 | 35 | 55 | 80 | 85 | 90 | 90 | 95 | 95 | 100 |
| Second class fare | 5 | 5 | 5-10 | 10 | 10 | 15 | 15 | 15 | 15 | 15 |

(Second class by slab: 1-20 km Rs 5, 21-45 km Rs 10, 46-70 km Rs 15.)

## 2. Chargeable distance (estimated from OpenStreetMap)

Indian Railways charges on its own station-distance table, which could not be obtained (the Central Railway time table prints no kilometres). As for Mumbai, the distance is measured on OpenStreetMap track geometry:

- `scripts/build_distances.py` routes the shortest path on the OSM main line from Pune Junction to Lonavala and projects each station onto it (Pune Junction - Lonavala 63.92 km); the pair distance is the difference of the two stations' positions. The line has no alternative route.
- chargeable km = OSM km + 0.3, rounded to the nearest km (the Mumbai rule).

**Slab edges.** 64 of the 272 directed pairs are flagged in the `near_slab_edge` column of `data/fares/pair_fares.csv`: one km more or less would change the fare in the listed classes. Those fares are the best estimate but may differ from the ticket by one slab. This includes the 11 pairs that earlier versions left out for that reason.

## 3. Checks against published figures

- **Second Class from Pune Junction:** all 16 fares (Rs 5 / 10 / 15 by station) agree with a third-party 2024 listing (punelonavalalocal.com; used as a check only, not as a data source), including Akurdi (Rs 5), which is a flagged near-edge pair.
- **First Class, rule:** the Mumbai repository's first-class rule (`ceil5(basic x 1.05)`) reproduces its published Western Railway Churchgate-chart fares in the 1-10 km slab (Rs 25), where MUTP is Rs 0, and in other slabs once MUTP is added (see its `fare_check.md`). That confirms the GST and rounding steps; the Pune amounts are the same rule without MUTP.
- **First Class, Pune:** **no official Central Railway, Railway Board or press figure for a Pune First Class ticket was found.** An aggregator listing (ixigo, Nov 2026) shows "FC INR 295" for Pune - Lonavala (64 km) and for Talegaon - Pune (34 km) alike, which cannot be a distance fare and appears to be a placeholder; it was not used. So the Pune First Class amounts rest on the rule above and have not been confirmed against a Pune ticket.

## 4. In the GTFS

Same model as the Mumbai feed (`docs/fare_method.md` there), for one network.

- `fare_leg_rules.txt`: 544 rules, one per directed pair and class (network `pune_suburban`, areas = stations).
- `fare_products.txt`: 20 rows = 10 amounts (3 Second, 7 First) x 2 media. `fare_media.txt`: `paper_ticket` (type 1: booking office or ATVM) and `railone_app` (type 4: the RailOne mobile app). Both media are priced the same, as in Mumbai. RailOne is the official Indian Railways app for unreserved (including suburban) tickets; it replaced the UTS on Mobile app on 1 March 2026 (Ministry of Railways / CRIS notice; PIB 18 Mar 2026), so the medium is `railone_app`, not `uts_app`. Same price on both media, as in Mumbai.
- `networks.txt` / `route_networks.txt`: network `pune_suburban` = route `PUNE_LNL`.
- `fare_leg_join_rules.txt`: `pune_suburban` to `pune_suburban`. Pune is one line, so this only matters for journeys that change trains at an intermediate station: a trip on a short working (21 of the 42 trips start or end at Shivajinagar or Talegaon) followed by a through train is priced as one ticket on the end-to-end pair, not as two. `fare_transfer_rules` are deliberately not used (they would add a transfer fare to each leg's fare).

## 5. Not included

- Child (half) fares, return tickets, season tickets (MST/QST): GTFS Fares v2 has no product for a validity period; concession and quota tickets.
- Pune - Daund - Baramati DEMUs (ordinary non-suburban services).
