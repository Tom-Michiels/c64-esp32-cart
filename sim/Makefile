# System simulation: C64 + cartridge netlist + firmware.  make test
HW      ?= ../hardware
CHIPS    = third_party/chips
FW       = ../firmware/core
B        = build
CFLAGS   = -std=c11 -O2 -g -Wall -Wextra -Wno-unused-variable -Wno-unused-const-variable -Wno-unused-function -I. -I$(CHIPS)
ROMS    ?= /Applications/vice-arm64-gtk3-3.9/VICE.app/Contents/Resources/share/vice/C64
DOOM     = ../doom
ASM      = $(patsubst tests/%.asm,$(B)/%.prg,$(wildcard tests/*.asm)) $(B)/c64doom_cart.prg

all: $(B)/simtest $(ASM)

$(B):
	mkdir -p $(B)

$(B)/cart_netlist.h: gen_cmodel.py $(HW)/netlist.py $(HW)/gal.py | $(B)
	python3 gen_cmodel.py $(HW) > $@

$(B)/sys.o: sys.c sys.h netsim.h esp.h $(B)/cart_netlist.h
	$(CC) $(CFLAGS) -Wno-unused-parameter -Wno-sign-compare -Wno-missing-field-initializers -c -o $@ sys.c

$(B)/tests.o: proofs.c $(DOOM)/host/cart/link.h

$(B)/%.o: %.c netsim.h esp.h sys.h $(B)/cart_netlist.h
	$(CC) $(CFLAGS) -c -o $@ $<

$(B)/bus.o: $(FW)/bus.c $(FW)/bus.h $(FW)/hal.h $(FW)/pins.h | $(B)
	$(CC) $(CFLAGS) -c -o $@ $<

# the Doom link as it will run on the ESP32, and its C64 program built for the cartridge
$(B)/link.o: $(DOOM)/host/cart/link.c $(DOOM)/host/cart/link.h $(DOOM)/host/cart/cart.h | $(B)
	$(CC) $(CFLAGS) -c -o $@ $<

$(B)/cart_bus.o: $(DOOM)/host/cart/cart_bus.c $(DOOM)/host/cart/cart.h $(FW)/bus.h | $(B)
	$(CC) $(CFLAGS) -c -o $@ $<

$(B)/c64doom_cart.prg: $(DOOM)/c64/c64doom.asm | $(B)
	64tass -a -q --cbm-prg -D CART=1 -o $@ $<

$(B)/simtest: $(B)/sys.o $(B)/netsim.o $(B)/esp.o $(B)/tests.o $(B)/bus.o $(B)/link.o $(B)/cart_bus.o
	$(CC) -o $@ $^ -lpthread -lm

$(B)/%.prg: tests/%.asm | $(B)
	64tass -a -q --cbm-prg -o $@ $<

test: all
	$(B)/simtest --roms $(ROMS) all

clean:
	rm -rf $(B)
