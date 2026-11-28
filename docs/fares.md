# Pune suburban fares: what is published and why

## Official table

Railway Board, **Commercial Circular 24 of 2025** (25 Dec 2025), enclosure *Basic fare of ORDINARY SERVICES w.e.f 26.12.2025*, columns **Suburban / Second Class / Minimum Chargeable fare** and **Suburban / First Class / Basic Fare**. The circular and [PIB PRID 2208532](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2208532) (25 Dec 2025) state that suburban single-journey fares did **not** change on 26 Dec 2025.

- Circular (official): <https://indianrailways.gov.in/railwayboard/uploads/directorate/traffic_comm/Comm_Cir_2025/CC_24_2025.pdf>. It is not reachable from the build host, and the Wayback Machine has no copy.
- Read from the [CommercialPedia-hosted scan](https://pdfs.commercialpedia.in/downloads/railway-letters/2025-commercial-circular-24-passenger-basic-fare-rationalization.pdf) (page 5 of 61, slabs 1-80 km transcribed to `data/fares/suburban_fare_table_2025-12-26.csv`; "Other charges" on page 4).
- The Second Class **basic fare** column matches the Railway Board "Revised Second Ordinary (Suburban) Fare Table" (`rb.indianrailways.gov.in/uploads/directorate/Rev-2nd-ordy-Suburban_240614.pdf`, seen only as a search excerpt for slabs 1-80 km).
- "Other charges" (page 4): Suburban Second and First Class have **no reservation fee and no superfast charge**.

## What a Second Class ticket costs

The fare charged is the **Minimum Chargeable fare** of the distance slab (the basic fare is lower or higher by a rupee or two and is not what is charged: for example 61-65 km has basic 14 and chargeable 15, and the full Pune Junction - Lonavala ticket is 15).

| Slab (km) | 1-20 | 21-45 | 46-70 |
|---|---|---|---|
| Second Class chargeable fare | 5 | 10 | 15 |

## Which pairs are published

The charged (tariff) distance of each pair is not published by any source reachable from here. The feed therefore uses the OSM track distance between the two stations (`data/osm_chainage.csv`; Pune Junction - Lonavala 63.9 km against the 63 km Wikipedia gives), widens it by +/-1.5 km (`DIST_TOL_KM`), and publishes a pair **only if the fare is identical across the whole band**. 125 of the 136 pairs pass (65 at Rs 5, 48 at Rs 10, 12 at Rs 15), each in both directions (250 `fare_leg_rules`). The other 11 sit within 1.5 km of the 20/21 km or 45/46 km slab edge and are **not published** (`data/fares/unpublished_pairs.csv`). They can be added once the official tariff distance or the as-sold fare is known.

This is a lookup in the official fare table at a bounded distance, not a fitted or estimated fare. It has **not** been checked against a ticket sold by Indian Railways (sales are at counters, ATVMs and the RailOne app, which need a person). As a cross-check only, a third-party 2024 listing of Second Class fares from Pune Junction (punelonavalalocal.com; not used as a data source) agrees with all 15 pairs from Pune Junction that are published here; for Akurdi (not published here, 19.7 km by OSM) it lists Rs 5, which is the cheaper candidate.

## Not published

- **First Class.** The table gives only a *basic* fare (for example Rs 90 for 61-65 km) and says fares are "rounded off as per existing principles". The amount actually sold after that rounding is not in any source reachable from here. First Class does exist on the Pune-Lonavala EMUs (Hindustan Times, 12 Apr 2023). The slab values are kept in the CSV for later.
- Child (half) fares, season tickets, concession and quota tickets.
- Pune - Daund - Baramati DEMU: not charged on the suburban table, no timetable or distance source, so out of v1.
- Any IRCTC / NTES / RailRadar data. Nothing here was taken from those sites.
