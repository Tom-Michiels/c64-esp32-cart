CC      = cc
CFLAGS  = -O2 -g -Wall -Wextra -Ihost
B       = build

CART    = host/cart/cart_vice.c host/cart/link.c

DG      = host/doomgeneric-src/doomgeneric
DG_SRC  = $(filter-out $(DG)/doomgeneric_%.c $(DG)/i_sdl%.c $(DG)/i_allegro%.c, $(wildcard $(DG)/*.c))
DG_OBJ  = $(patsubst $(DG)/%.c, $(B)/doom/%.o, $(DG_SRC))
DG_DEFS = -DFEATURE_SOUND -DDOOMGENERIC_RESX=320 -DDOOMGENERIC_RESY=200
HOST    = host/main_c64.c host/convert/convert.c host/audio/audio.c host/audio/dg_sound.c $(CART)

all: $(B)/c64doom.prg $(B)/test_pattern $(B)/test_audio $(B)/preview $(B)/c64doom-host

# The Doom engine is third-party code: built as is, warnings off.
$(B)/doom/%.o: $(DG)/%.c | $(B)/doom
	$(CC) -O2 -g -w $(DG_DEFS) -Ihost/shim -c -o $@ $<

$(B)/c64doom-host: $(HOST) $(DG_OBJ) host/cart/*.h host/convert/*.h host/audio/*.h
	$(CC) $(CFLAGS) $(DG_DEFS) -I$(DG) -o $@ $(HOST) $(DG_OBJ) -lpthread -lm

$(B)/preview: tools/preview.c host/convert/convert.c host/convert/convert.h | $(B)
	$(CC) $(CFLAGS) -o $@ tools/preview.c host/convert/convert.c -lm

$(B)/doom: | $(B)
	mkdir -p $(B)/doom

$(B)/c64doom.prg: c64/c64doom.asm | $(B)
	64tass -a -q --cbm-prg -o $@ --vice-labels -l $(B)/c64doom.lbl $<

$(B)/test_pattern: host/test_pattern.c $(CART) host/cart/*.h | $(B)
	$(CC) $(CFLAGS) -o $@ host/test_pattern.c $(CART) -lpthread

$(B)/test_audio: host/test_audio.c host/audio/audio.c $(CART) host/cart/*.h host/audio/audio.h | $(B)
	$(CC) $(CFLAGS) -o $@ host/test_audio.c host/audio/audio.c $(CART) -lpthread -lm

$(B):
	mkdir -p $(B)

clean:
	rm -rf $(B)

.PHONY: all clean
