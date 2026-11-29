# Pune suburban fares: what is published and why

## Official table

Railway Board, **Commercial Circular 24 of 2025** (25 Dec 2025), enclosure *Basic fare of ORDINARY SERVICES w.e.f 26.12.2025*, columns **Suburban / Second Class / Minimum Chargeable fare** and **Suburban / First Class / Basic Fare**. The circular and [PIB PRID 2208532](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2208532) (25 Dec 2025) state that suburban single-journey fares did **not** change on 26 Dec 2025.

- Circular (official): <https://indianrailways.gov.in/railwayboard/uploads/directorate/traffic_comm/Comm_Cir_2025/CC_24_2025.pdf>. 
- The same table, as selectable text, is in the Railway Board *Coaching Tariff* (TAG 2026) "Fares.pdf" (<https://rb.indianrailways.gov.in/uploads/directorate/coaching/TAG_2026/Fares.pdf>, "Basic fare of ORDINARY SERVICES w.e.f 01.07.2025", sha256 `ff46c8ffd503b07cc8e0248f062f4482ba1b25e78f109bd2483e03ad7bd14134`). The 16 slabs transcribed here (1-80 km, all four suburban columns used) were compared programmatically with it: no differences.
- First transcribed from the [CommercialPedia-hosted scan](https://pdfs.commercialpedia.in/downloads/railway-letters/2025-commercial-circular-24-passenger-basic-fare-rationalization.pdf) (page 5 of 61, slabs 1-80 km transcribed to `data/fares/suburban_fare_table_2025-12-26.csv`; "Other charges" on page 4).
- The Second Class **basic fare** column matches the Railway Board "Revised Second Ordinary (Suburban) Fare Table" (`rb.indianrailways.gov.in/uploads/directorate/Rev-2nd-ordy-Suburban_240614.pdf`, seen only as a search excerpt for slabs 1-80 km).
- "Other charges" (page 4): Suburban Second and First Class have **no reservation fee and no superfast charge**.

## What a Second Class ticket costs

The fare charged is the **Minimum Chargeable fare** of the distance slab (the basic fare is lower or higher by a rupee or two and is not what is charged: for example 61-65 km has basic 14 and chargeable 15, and the full Pune Junction - Lonavala ticket is 15).

| Slab (km) | 1-20 | 21-45 | 46-70 |
|---|---|---|---|
| Second Class chargeable fare | 5 | 10 | 15 |

## Which pairs are published

The charged (tariff) distance of each pair is not published by any source reachable from here. The feed therefore uses the OSM track distance between the two stations (`data/osm_chainage.csv`; Pune Junction - Lonavala 63.9 km against the 63 km Wikipedia gives), widens it by +/-1.5 km (`DIST_TOL_KM`), and publishes a pair **only if the fare is identical across the whole band**. 125 of the 136 pairs pass (65 at Rs 5, 48 at Rs 10, 12 at Rs 15), each in both directions (250 `fare_leg_rules`). The other 11 sit within 1.5 km of the 20/21 km or 45/46 km slab edge and are **not published** (`data/fares/unpublished_pairs.csv`). They can be added once the official tariff distance or the as-sold fare is known.

This is a computed fare: a lookup in the official fare table at a bounded distance. It has **not** been checked against a ticket sold by Indian Railways (sales are at counters, ATVMs and the RailOne app, which need a person). As a cross-check only, a third-party 2024 listing of Second Class fares from Pune Junction (punelonavalalocal.com; not used as a data source) agrees with all 15 pairs from Pune Junction that are published here; for Akurdi (not published here, 19.7 km by OSM) it lists Rs 5, which is the cheaper candidate.

## Not published

- **First Class.** The table gives only a *basic* fare for suburban First Class (for example Rs 90 for 61-65 km); unlike Second Class it has no "minimum chargeable fare" column, and Circular 24 only says fares are "rounded off as per existing principles". The amount sold can differ from the basic fare: Mumbai First Class single fares were reported at Rs 85 for CSMT-Thane (33-34 km, slab basic Rs 72) and Rs 100 for CSMT-Kalyan (slab basic Rs 85) (NDTV, 5 May 2022, citing Central Railway), while CSMT-Dadar (Rs 25) and CSMT-Kurla (Rs 50) match the table. So a computed Pune First Class amount would be a guess. First Class does exist on the Pune-Lonavala EMUs (Hindustan Times, 12 Apr 2023). The slab values are kept in the CSV; they can be published once the rounding rule or one sold Pune ticket confirms the amount.
- Child (half) fares, season tickets, concession and quota tickets.
- Pune - Daund - Baramati DEMU: not charged on the suburban table, no timetable or distance source, so out of v1.
- Any IRCTC / NTES / RailRadar data. Nothing here was taken from those sites.
