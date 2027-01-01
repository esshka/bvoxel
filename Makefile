BLOOD ?= blood

.PHONY: all check test demo

all: out/mine

out/mine: workspace.blood $(shell find pkg apps vendor -name '*.blood')
	mkdir -p out
	$(BLOOD) build mine.main -o $@

check:
	$(BLOOD) check
	$(BLOOD) lint pkg apps

# Tests tagged gpu need an adapter.
test:
	$(BLOOD) test pkg --release
	$(BLOOD) test vendor/mpm-gpu/live_tests.blood --release

# Digs a mine, floods it, saves, opens it again. Pictures go to out/pictures.
demo: out/mine
	rm -rf out/save
	./out/mine out/save out/pictures
