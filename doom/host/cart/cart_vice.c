/* cart backend: VICE binary monitor (x64sc -binarymonitor), API version 2.
 *
 * The "DMA" is the monitor's memory get/set while the emulated CPU is
 * stopped on an exec checkpoint at C64_SYNC_ADDR.
 */
#include "cart.h"
#include "c64mem.h"

#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define STX 0x02
#define API 0x02

#define CMD_MEM_GET        0x01
#define CMD_MEM_SET        0x02
#define CMD_CHECKPOINT_SET 0x12
#define CMD_CHECKPOINT_DEL 0x13
#define CMD_DISPLAY_GET    0x84
#define CMD_PALETTE_GET    0x91
#define CMD_JOYPORT_SET    0xa2
#define CMD_EXIT           0xaa
#define RESP_STOPPED       0x62
#define EVENT_ID           0xffffffffu

static int sock = -1;
static uint32_t next_id = 1;
static int stopped;                 /* emulator is currently in the monitor */
static unsigned long bytes_written;
static uint32_t checkpoint_num;

static uint8_t *rbuf;
static size_t rbuf_cap;

static int send_all(const uint8_t *p, size_t n) {
    while (n) {
        ssize_t w = send(sock, p, n, 0);
        if (w < 0) { if (errno == EINTR) continue; return -1; }
        p += w; n -= (size_t)w;
    }
    return 0;
}

static int recv_all(uint8_t *p, size_t n) {
    while (n) {
        ssize_t r = recv(sock, p, n, 0);
        if (r == 0) return -1;
        if (r < 0) { if (errno == EINTR) continue; return -1; }
        p += r; n -= (size_t)r;
    }
    return 0;
}

static void put16(uint8_t *p, unsigned v) { p[0] = v & 0xff; p[1] = (v >> 8) & 0xff; }
static void put32(uint8_t *p, uint32_t v) { put16(p, v & 0xffff); put16(p + 2, v >> 16); }
static uint32_t get32(const uint8_t *p) {
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static int send_cmd(uint8_t type, const uint8_t *body, size_t blen,
                    const uint8_t *extra, size_t elen, uint32_t *id_out) {
    uint8_t hdr[11];
    hdr[0] = STX; hdr[1] = API;
    put32(hdr + 2, (uint32_t)(blen + elen));
    put32(hdr + 6, next_id);
    hdr[10] = type;
    *id_out = next_id++;
    if (send_all(hdr, sizeof hdr)) return -1;
    if (blen && send_all(body, blen)) return -1;
    if (elen && send_all(extra, elen)) return -1;
    return 0;
}

/* Read one response. Body is left in rbuf. */
static int read_resp(uint8_t *type, uint8_t *err, uint32_t *id, size_t *blen) {
    uint8_t hdr[12];
    if (recv_all(hdr, sizeof hdr)) return -1;
    if (hdr[0] != STX) { fprintf(stderr, "cart_vice: bad response header\n"); return -1; }
    *blen = get32(hdr + 2);
    *type = hdr[6];
    *err = hdr[7];
    *id = get32(hdr + 8);
    if (*blen > rbuf_cap) {
        rbuf_cap = *blen + 1024;
        rbuf = realloc(rbuf, rbuf_cap);
        if (!rbuf) return -1;
    }
    if (*blen && recv_all(rbuf, *blen)) return -1;
    if (*id == EVENT_ID && *type == RESP_STOPPED) stopped = 1;
    return 0;
}

/* Wait for the response to request `id`, skipping unsolicited events. */
static int wait_resp(uint32_t id, uint8_t want_type, size_t *blen) {
    for (;;) {
        uint8_t type, err; uint32_t rid;
        if (read_resp(&type, &err, &rid, blen)) return -1;
        if (rid != id) continue;
        if (err) { fprintf(stderr, "cart_vice: command 0x%02x failed, error 0x%02x\n", want_type, err); return -1; }
        if (type == want_type) return 0;
    }
}

int cart_open(const char *host, int port) {
    struct sockaddr_in sa;
    memset(&sa, 0, sizeof sa);
    sa.sin_family = AF_INET;
    sa.sin_port = htons((uint16_t)port);
    if (inet_pton(AF_INET, host, &sa.sin_addr) != 1) return -1;

    sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock < 0) return -1;
    if (connect(sock, (struct sockaddr *)&sa, sizeof sa) < 0) { close(sock); sock = -1; return -1; }
    int one = 1;
    setsockopt(sock, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);

    /* Exec checkpoint on the sync point. Any command stops the emulator,
     * so release it afterwards and let it run into the checkpoint. */
    uint8_t body[8];
    put16(body, C64_SYNC_ADDR);
    put16(body + 2, C64_SYNC_ADDR);
    body[4] = 1;    /* stop when hit */
    body[5] = 1;    /* enabled */
    body[6] = 0x04; /* exec */
    body[7] = 0;    /* not temporary */
    uint32_t id; size_t blen;
    if (send_cmd(CMD_CHECKPOINT_SET, body, sizeof body, NULL, 0, &id)) return -1;
    if (wait_resp(id, 0x11, &blen)) return -1;
    checkpoint_num = get32(rbuf);
    stopped = 1;
    return cart_release();
}

void cart_close(void) {
    if (sock < 0) return;
    /* Remove the checkpoint and let the C64 run on, or VICE would sit in
     * the monitor forever once we are gone. */
    uint8_t body[4];
    uint32_t id; size_t blen;
    put32(body, checkpoint_num);
    if (cart_wait_sync() == 0 &&
        send_cmd(CMD_CHECKPOINT_DEL, body, sizeof body, NULL, 0, &id) == 0 &&
        wait_resp(id, CMD_CHECKPOINT_DEL, &blen) == 0)
        cart_release();
    close(sock);
    sock = -1;
}

/* Debug aid, emulator only: hold a joystick in the given state
 * (bit 0 up, 1 down, 2 left, 3 right, 4 fire; 1 = pressed).
 * Needs x64sc -controlport2device 37 ("Joyport I/O simulation"), which
 * takes raw line levels: pressed = low. */
int cart_debug_joystick(int port, int value) {
    uint8_t body[4];
    uint32_t id; size_t blen;
    put16(body, (unsigned)port);
    put16(body + 2, (unsigned)(~value & 0xff));
    if (send_cmd(CMD_JOYPORT_SET, body, sizeof body, NULL, 0, &id)) return -1;
    return wait_resp(id, CMD_JOYPORT_SET, &blen);
}

/* Debug aid, emulator only: save what the emulated screen shows as a PPM. */
int cart_debug_screenshot(const char *path) {
    uint8_t pal[256][3];
    uint8_t body[2] = { 1, 0 };         /* VIC-II, 8-bit indexed */
    uint32_t id; size_t blen;
    memset(pal, 0, sizeof pal);
    if (send_cmd(CMD_PALETTE_GET, body, 1, NULL, 0, &id)) return -1;
    if (wait_resp(id, CMD_PALETTE_GET, &blen)) return -1;
    unsigned n = rbuf[0] | rbuf[1] << 8;
    size_t off = 2;
    for (unsigned i = 0; i < n && i < 256 && off + 4 <= blen; i++) {
        memcpy(pal[i], rbuf + off + 1, 3);
        off += 1u + rbuf[off];
    }
    if (send_cmd(CMD_DISPLAY_GET, body, 2, NULL, 0, &id)) return -1;
    if (wait_resp(id, CMD_DISPLAY_GET, &blen)) return -1;
    uint32_t flen = get32(rbuf);
    unsigned w = rbuf[4] | rbuf[5] << 8;
    unsigned xo = rbuf[8] | rbuf[9] << 8, yo = rbuf[10] | rbuf[11] << 8;
    unsigned iw = rbuf[12] | rbuf[13] << 8, ih = rbuf[14] | rbuf[15] << 8;
    const uint8_t *pix = rbuf + 4 + flen;
    FILE *f = fopen(path, "wb");
    if (!f) return -1;
    fprintf(f, "P6\n%u %u\n255\n", iw, ih);
    for (unsigned y = 0; y < ih; y++)
        for (unsigned x = 0; x < iw; x++)
            fwrite(pal[pix[(y + yo) * w + x + xo]], 1, 3, f);
    fclose(f);
    return 0;
}

int cart_wait_sync(void) {
    while (!stopped) {
        uint8_t type, err; uint32_t id; size_t blen;
        if (read_resp(&type, &err, &id, &blen)) return -1;
    }
    return 0;
}

int cart_read(uint16_t addr, uint8_t *buf, size_t len) {
    if (!len) return 0;
    uint8_t body[8];
    body[0] = 0;                        /* no side effects */
    put16(body + 1, addr);
    put16(body + 3, (unsigned)(addr + len - 1));
    body[5] = 0;                        /* main memory */
    put16(body + 6, 0);                 /* bank: as the CPU sees it */
    uint32_t id; size_t blen;
    if (send_cmd(CMD_MEM_GET, body, sizeof body, NULL, 0, &id)) return -1;
    if (wait_resp(id, CMD_MEM_GET, &blen)) return -1;
    if (blen < 2 + len) return -1;
    memcpy(buf, rbuf + 2, len);
    return 0;
}

int cart_write(uint16_t addr, const uint8_t *buf, size_t len) {
    if (!len) return 0;
    uint8_t body[8];
    body[0] = 1;                        /* with side effects: reaches I/O */
    put16(body + 1, addr);
    put16(body + 3, (unsigned)(addr + len - 1));
    body[5] = 0;
    put16(body + 6, 0);
    uint32_t id; size_t blen;
    if (send_cmd(CMD_MEM_SET, body, sizeof body, buf, len, &id)) return -1;
    if (wait_resp(id, CMD_MEM_SET, &blen)) return -1;
    bytes_written += len;
    return 0;
}

/* The emulator loses its own speed regulation every time the monitor stops
 * it, so we pace it: one release per PAL frame. (With an audio device
 * active each stop costs VICE far more than a frame, and it runs slow.) */
static void pace(void) {
    static double next;
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    double now = (double)ts.tv_sec + ts.tv_nsec * 1e-9;
    if (next < now - 0.1 || next > now + 0.1) next = now;   /* first call, or we fell behind */
    if (next > now) {
        double d = next - now;
        ts.tv_sec = 0;
        ts.tv_nsec = (long)(d * 1e9);
        nanosleep(&ts, NULL);
    }
    next += 1.0 / C64_FRAME_HZ;
}

int cart_release(void) {
    uint32_t id; size_t blen;
    pace();
    if (send_cmd(CMD_EXIT, NULL, 0, NULL, 0, &id)) return -1;
    if (wait_resp(id, CMD_EXIT, &blen)) return -1;
    stopped = 0;
    return 0;
}

void cart_set_tick(void (*fn)(void), unsigned period_ns) { (void)fn; (void)period_ns; }   /* the monitor stops the timers too */

unsigned long cart_take_bytes_written(void) {
    unsigned long n = bytes_written;
    bytes_written = 0;
    return n;
}
