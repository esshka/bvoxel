BLOOD ?= blood

.PHONY: all check test demo flight explore

all: out/mine

out/mine: workspace.blood $(shell find pkg apps vendor -name '*.blood')
	mkdir -p out
	$(BLOOD) build mine.main -o $@

check:
	$(BLOOD) check
	$(BLOOD) lint pkg apps

# Tests tagged gpu need an adapter.
test:
	$(BLOOD) test pkg apps --release
	$(BLOOD) test vendor/mpm-gpu/live_tests.blood --release

out/flight: workspace.blood $(shell find pkg apps vendor -name '*.blood')
	mkdir -p out
	$(BLOOD) build flight.main -o $@

out/explore: workspace.blood $(shell find pkg apps vendor -name '*.blood')
	mkdir -p out
	$(BLOOD) build explore.main -o $@

# A window on the planet. The holes are kept in saves/earth.
explore: out/explore
	./out/explore

flight: out/flight
	./out/flight

# Digs a mine, floods it, saves, opens it again. Pictures go to out/pictures.
demo: out/mine
	rm -rf out/save
	./out/mine out/save out/pictures
