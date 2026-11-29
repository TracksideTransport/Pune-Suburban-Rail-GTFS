VALIDATOR ?= gtfs-validator-8.0.1-cli.jar
.PHONY: all osm distances fares gtfs validate
all: distances fares gtfs
osm:       ; python3 scripts/fetch_osm.py
distances: ; python3 scripts/build_distances.py
fares:     ; python3 scripts/compute_pair_fares.py
gtfs:      ; python3 scripts/build_gtfs.py
validate:  ; java -jar $(VALIDATOR) -i release/pune-suburban-rail-gtfs.zip -o release/validation --country_code in
