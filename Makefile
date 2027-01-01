BLOOD ?= blood
ARGS ?=
APP = build/bvoxel.app/Contents
SOURCES := $(shell find pkg apps vendor -name '*.blood')

.PHONY: all check test demo flight survey exchange agent explore web mac-app bundle icon

all: build/explore build/mine build/flight build/survey build/exchange build/agent

build/%: workspace.blood $(SOURCES)
	mkdir -p build
	$(BLOOD) build --release $*.main -o $@

check:
	$(BLOOD) check
	$(BLOOD) lint pkg apps

# Tests tagged gpu need an adapter.
test:
	$(BLOOD) test pkg apps --release

# A window on the planet. The holes are kept in saves/living.
explore: build/explore
	./build/explore $(ARGS)

flight: build/flight
	./build/flight $(ARGS)

# Checks the sea and the climate, and takes the pictures of the route.
survey: build/survey
	mkdir -p out
	./build/survey out/survey $(ARGS)

# Checks what water, crate, rock and sea do to each other, with pictures.
exchange: build/exchange
	rm -rf out/exchange
	mkdir -p out
	./build/exchange out/exchange $(ARGS)

# The game for a program, see docs/agent.md. After this the next call of a tool
# runs the new code.
agent: build/agent

# Digs a mine, floods it, saves, opens it again. Pictures go to out/pictures.
demo: build/mine
	rm -rf out/save
	mkdir -p out
	./build/mine out/save out/pictures

# The live page. Needs wasm-ld, or its path in BLOOD_WASM_LD.
web:
	$(BLOOD) build --opt z --target wasm32-unknown-unknown --emit cdylib explore_web.run -o site/live/explore.wasm
	for f in vendor/bphysics/vendor/bcompute/vendor/LICENSE vendor/bphysics/vendor/bcompute/vendor/THIRD-PARTY-NOTICES.md vendor/bphysics/vendor/bbox3d/LICENSE vendor/bphysics/vendor/bbox3d/THIRD-PARTY-NOTICES.md \
		pkg/bvoxel/TRANSVOXEL-LICENSE; do printf '%s\n\n' "== $$f"; cat "$$f"; echo; done > site/live/notices.txt

# The app starts in /, so its launcher names a save directory.
mac-app: build/explore
	mkdir -p $(APP)/MacOS $(APP)/Resources
	cp apps/explore/macos/Info.plist $(APP)/Info.plist
	cp apps/explore/macos/AppIcon.icns $(APP)/Resources/AppIcon.icns
	cp pkg/bvoxel/TRANSVOXEL-LICENSE $(APP)/Resources/Transvoxel-LICENSE
	cp vendor/bphysics/vendor/bcompute/vendor/LICENSE $(APP)/Resources/bgpu-LICENSE
	cp vendor/bphysics/vendor/bcompute/vendor/THIRD-PARTY-NOTICES.md $(APP)/Resources/bgpu-NOTICES.md
	cp vendor/bphysics/vendor/bbox3d/LICENSE $(APP)/Resources/bbox3d-LICENSE
	cp vendor/bphysics/vendor/bbox3d/THIRD-PARTY-NOTICES.md $(APP)/Resources/bbox3d-NOTICES.md
	cp build/explore $(APP)/MacOS/explore
	install -m 755 apps/explore/macos/launch.sh $(APP)/MacOS/bvoxel
	codesign --force --sign - --timestamp=none $(APP)/MacOS/explore
	codesign --force --sign - --timestamp=none build/bvoxel.app
	codesign --verify --strict build/bvoxel.app

bundle: mac-app
	mkdir -p out
	ditto -c -k --keepParent build/bvoxel.app out/bvoxel-macos-arm64.zip

icon:
	sh tools/icon.sh
