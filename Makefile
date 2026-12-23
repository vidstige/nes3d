NESASM ?= nesasm
PYTHON = gen/venv/bin/python
SOURCES = $(wildcard gen/*.py)

all: build/icosahedron.nes build/torus.nes

# nesasm finds the included assets through NES_INCLUDE
build/%.nes: nes3d.asm build/%/lookup.bin
	NES_INCLUDE=build/$* $(NESASM) nes3d.asm
	mv nes3d.nes $@
	rm -f nes3d.fns

build/icosahedron/lookup.bin: $(SOURCES) gen/icosaedron.obj | gen/venv
	$(PYTHON) gen/lossless.py build/icosahedron

build/torus/lookup.bin: $(SOURCES) | gen/venv
	$(PYTHON) gen/lossy.py build/torus

gen/venv:
	python3 -m venv gen/venv
	gen/venv/bin/pip install -r gen/requirements.txt

test: | gen/venv
	$(PYTHON) -m pytest -q gen

clean:
	rm -rf build

.PHONY: all test clean
