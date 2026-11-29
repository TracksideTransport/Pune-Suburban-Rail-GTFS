# Timetable source

**Central Railway, "Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026"**, Time Table > Pune Suburban page of the Central Railway portal (page "Last Reviewed: 04-08-2026"):

- Page: <https://oldcr.indianrailways.gov.in/view_section.jsp?fontColor=black&backgroundColor=LIGHTSTEELBLUE&lang=0&id=0,5,2361>
- Up (Pune - Lonavala), PDF `PTT PUNE-LNL.pdf`: <https://oldcr.indianrailways.gov.in/cris//uploads/files/1781160272318-PTT%20PUNE-LNL.pdf> (sha256 `21b80e96ffd59e30d7b599704288c798376af8c0124151456d8ff8a7dddf6ca6`)
- Down (Lonavala - Pune), PDF `PTT LNL-PUNE.pdf`: <https://oldcr.indianrailways.gov.in/cris//uploads/files/1781160194413-PTT%20LNL-PUNE.pdf> (sha256 `a5a9354ac395ce69964e454305e68c7ae5fbc724fef3e0286cccb37335fd5f94`)
- Both PDFs are printouts of a Google Sheet titled "PTT (WTT-22)" (created 11 Jun 2026), sheet heading "PUBLIC DEPARTURE TIME". Retrieved 28 Nov 2026 (two requests, via an India-exit proxy because the site refuses connections from the build host's own network). The PDFs themselves are not stored in this repository.

What the sheet contains: 21 up and 21 down trains, 17 stations, one public time per station per train. Markers: `x` = train does not call or does not run there, `Thr...` = runs through without stopping (down trains only: `99821` runs through Malavli, Kamshet and Kanhe; `99831` runs through Malavli, Kanhe, Ghorawadi, Begdewadi and Khadki).

What it does **not** contain: running days (no footnote), platform numbers, train categories, or a separate arrival time. Therefore:

- every train is published as running **daily** (`calendar.txt` service `daily`) because the sheet shows no day restriction. This is the plain reading of an unannotated public timetable, not a statement by Central Railway;
- arrival time = departure time at every stop (the sheet's single time), and the times at each train's last station are arrival times;
- special, cancelled, or temporarily regulated trains are not modelled.

`cr_wtt_2026_cells.csv` is the machine-read sheet (`scripts/parse_cr_timetable.py` reads `pdftotext -bbox` output of the two PDFs by cell coordinates). `scripts/build_timetable.py` checks that every run is contiguous, that `x` markers occur only outside a train's run, and that times never go backwards (after midnight they roll over to 24:xx), then writes `trips.csv`, `stop_times.csv` and `calendar.csv`. The result was checked against the PDF images and against the origin/destination times on Wikipedia's Pune Suburban Railway page (for example `99812` 09:57 - 11:20, `99908` 23:15 - 00:05, `99905` Talegaon 09:57).
