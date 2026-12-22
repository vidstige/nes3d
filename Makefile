NESASM ?= nesasm
ASSETS = gen/image-0000.chr gen/image-1000.chr gen/lookup.bin

nes3d.nes: nes3d.asm $(ASSETS)
	$(NESASM) nes3d.asm

# main.py writes all assets in one go
gen/lookup.bin: gen/*.py gen/icosaedron.obj | gen/venv
	cd gen && venv/bin/python main.py

gen/image-%.chr: gen/lookup.bin ;

gen/venv:
	python3 -m venv gen/venv
	gen/venv/bin/pip install numpy

clean:
	rm -f nes3d.nes nes3d.fns $(ASSETS)

.PHONY: clean
