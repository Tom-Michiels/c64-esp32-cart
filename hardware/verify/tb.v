// Nanosecond timing bench: the generated cartridge netlist between a C64
// bus model and an ESP32 that follows the firmware's protocol.
//   vvp tb.vvp +seed=N +corner=0|1|2
// The C64's timings (facts_c64.md) are drawn at random inside their
// measured or specified ranges for every run. Lines starting with
// "VIOLATION" are timing or protocol errors; the summary counts them.
`timescale 1ns/1ps

module keeper(inout w);             // bus capacitance: an undriven line keeps its level
    reg k;
    initial k = 1;
    assign (weak0, weak1) w = k;
    always @(w) if (w === 1'b0 || w === 1'b1) k = w;
endmodule

module tb;
    `include "build/dut.vh"
    integer seed, corner, errors, i, k;
    real CYC, HI, t_ads, t_mds, t_hd, t_ha, t_p1, t_p2, t_aec, t_aecf, t_vica, t_cas_cpu, t_cas_vic_min, t_cas_vic_max, t_ras, t_rw_rise, OP;
    function real rr(input real lo, input real hi);
        rr = lo + (hi - lo) * ($urandom % 1001) / 1000.0;
    endfunction

    reg started;
    initial started = 0;

    // ------------------------------------------------------ C64 side
    reg phi2, ba, aec;
    reg [15:0] ca, va; reg ca_en, va_en;
    reg [7:0] cd; reg cd_en;
    reg [7:0] rd; reg rd_en;                // C64 memory answering a read
    reg crw, crw_en;
    reg io1, io2, c64_reset;
    assign PHI2 = phi2, BA = ba;
    assign A = ca_en ? ca : 16'bz;
    assign (pull0, pull1) A = va_en ? va : 16'bz;   // the VIC's address drivers are weak next to a 74AHCT output:
                                                    // where both drive for a moment, the cartridge's level stands
    assign D = cd_en ? cd : 8'bz;
    assign D = rd_en ? rd : 8'bz;
    assign RW = crw_en ? crw : 1'bz;
    assign nIO1 = io1, nIO2 = io2, nROML = 1'b1, nROMH = 1'b1;
    assign (weak0, weak1) nDMA = 1'b1, nEXROM = 1'b1, nGAME = 1'b1, nIRQ = 1'b1, nNMI = 1'b1, nRESET = 1'b1;
    keeper ka[15:0] (A);
    keeper kd[7:0] (D);

    // R/W: pull-up resistor against the line's capacitance. After the last
    // driver lets go while it is low, it takes t_rw_rise to read as high.
    // (A change of drive strength alone raises no event, so this samples.)
    reg rwk, rising; reg [31:0] sv; real rise_at;
    assign (weak0, weak1) RW = rwk;
    initial begin rwk = 1; rising = 0; end
    always #0.5 begin
        $sformat(sv, "%v", RW);
        if (sv[23:0] == "St0" || sv[23:0] == "Pu0") begin rwk = 0; rising = 0; end
        else if (sv[23:0] == "St1" || sv[23:0] == "Pu1") begin rwk = 1; rising = 0; end
        else if (rwk == 0) begin
            if (!rising) begin rising = 1; rise_at = $realtime + t_rw_rise; end
            else if ($realtime >= rise_at) begin rwk = 1; rising = 0; end
        end
    end

    wire dma = (nDMA === 1'b0);
    always @(dma) if (dma) begin ca_en = 0; crw_en = 0; end      // /DMA takes the CPU off the bus at once

    // Address decoder, in its two stages: the PLA's /IO for $Dxxx (needs AEC high, no clock
    // term), then the 74LS139 that splits it by A11-A8. When the bus passes to the VIC, /IO
    // lingers for the PLA's delay while A8-A11 already show the VIC's address: if that is
    // 111x, /IO1 or /IO2 gives a short false pulse (the C64's "I/O glitch"). Delays are
    // transport delays here, so even the shortest pulse gets through.
    wire pla_io = aec && (A[15:12] === 4'hD);
    reg io_n;
    initial io_n = 1;
    always @(pla_io) io_n <= #(t_p1) ~pla_io;
    wire sel1 = !io_n && (A[11:8] === 4'hE), sel2 = !io_n && (A[11:8] === 4'hF);
    always @(sel1) io1 <= #(t_p2) ~sel1;
    always @(sel2) io2 <= #(t_p2) ~sel2;
    real trace_from, trace_to, io_release;
    initial begin
        if (!$value$plusargs("trace_from=%f", trace_from)) trace_from = -1;
        if (!$value$plusargs("trace_to=%f", trace_to)) trace_to = -1;
    end
    always @(phi2 or ba or dut.REQT or dut.ACKT or dut.BAS1 or dut.nAEN or dut.LE_D or dut.VALID or dut.WRQ or STB_D)
        if ($realtime >= trace_from && $realtime <= trace_to)
            $display("  %.1f phi2 %b ba %b B1 %b REQT %b ACKT %b WRQ %b VALID %b nAEN %b LE_D %b STB_D %b A %h D %h", $realtime, phi2, ba, dut.BAS1, dut.REQT, dut.ACKT, dut.WRQ, dut.VALID, dut.nAEN, dut.LE_D, STB_D, A, D);
    integer glitches;
    initial glitches = 0;
    always @(negedge io1 or negedge io2) if (!aec || phi2 === 1'b0) glitches = glitches + 1;

    // BA. While ba_play is set the video chip stops and frees the CPU at random, as on bad
    // lines and sprite lines: low for 3 to 47 cycles, sometimes high for one cycle only in
    // between. Each edge comes 40 ns before to 270 ns after the clock falls (6567: up to
    // 300 ns after its own clock, which leads PHI2 by 30 to 45 ns).
    reg ba_play;
    integer ba_falls;
    initial begin ba_play = 0; ba_falls = 0; end
    task ba_edge(input v); begin @(posedge phi2); #(HI + rr(-40, 270)) ba = v; end endtask
    always begin
        wait (started && ba_play);
        repeat (4 + $urandom % 40) @(negedge phi2);
        if (ba_play) begin
            ba_edge(0); ba_falls = ba_falls + 1;
            repeat (3 + $urandom % 45) @(negedge phi2);
            ba_edge(1);
            if ($urandom % 3 == 0) begin
                ba_edge(0); ba_falls = ba_falls + 1;
                repeat (3 + $urandom % 10) @(negedge phi2);
                ba_edge(1);
            end
        end
    end

    // CPU program: one entry per cycle
    reg [15:0] q_addr [0:4095]; reg q_rw [0:4095]; reg [7:0] q_data [0:4095];
    integer q_head, q_tail, lost_writes, cpu_cycles;
    reg cpu_on;
    reg [7:0] c64ram [0:65535];
    integer stray_certain, stray_possible, ram_writes, ram_bad;
    reg [15:0] exp_addr; reg [7:0] exp_data; reg exp_valid;
    reg [15:0] a_at_ras;

    real LO;
    always begin
        wait (started);
        // One cycle, starting at the falling edge of PHI2: the VIC's half, then the CPU's or the cartridge's.
        LO = CYC - HI;
        phi2 = 0;
        fork
            begin #(t_hd) cd_en = 0; rd_en = 0; end                    // what was on the data bus lets go
            begin
                #(t_cas_vic_min);
                if (RW !== 1'b1) stray_possible = stray_possible + 1;
                #(t_cas_vic_max - t_cas_vic_min);
                if (RW !== 1'b1) begin
                    stray_certain = stray_certain + 1;
                    if (stray_certain < 6) $display("VIOLATION c64ram: R/W still low in the VIC half at %.1f: stray write to %h", $realtime, A);
                end
                rd = $urandom; rd_en = (RW === 1'b1);                  // RAM answers the VIC
            end
            begin #(LO - t_aec) va_en = 0; rd_en = 0; aec = 1; end      // the VIC lets go a little before PHI2 rises
            begin #(LO) phi2 = 1; end
            begin
                #(LO + t_ads);
                if (!dma && !c64_reset && cpu_on && q_head != q_tail) begin
                    ca = q_addr[q_head]; ca_en = 1; crw = q_rw[q_head]; crw_en = 1;
                    if (!q_rw[q_head]) begin cd <= #(t_mds - t_ads) q_data[q_head]; cd_en <= #(t_mds - t_ads) 1'b1; end
                    q_head = (q_head + 1) % 4096; cpu_cycles = cpu_cycles + 1;
                end else if (dma && !c64_reset && cpu_on && q_head != q_tail && !q_rw[q_head]) begin
                    lost_writes = lost_writes + 1; q_head = (q_head + 1) % 4096;
                end else if (!dma && !c64_reset) begin
                    ca = 16'h00FF; ca_en = 1; crw = 1; crw_en = 1;      // CPU on a harmless read
                end
            end
            begin #(LO + t_ras) a_at_ras = A; end
            begin
                #(LO + t_cas_cpu);
                if (RW === 1'b0) begin                                 // the DRAM takes a write now
                    ram_writes = ram_writes + 1;
                    if (^A === 1'bx || ^D === 1'bx || A[7:0] !== a_at_ras[7:0]) begin
                        ram_bad = ram_bad + 1;
                        if (ram_bad < 6) $display("VIOLATION c64ram: write with address %h (row latched %h) data %h at %.1f", A, a_at_ras, D, $realtime);
                    end else begin
                        c64ram[A] = D;
                        if (exp_valid && (A !== exp_addr || D !== exp_data)) begin
                            ram_bad = ram_bad + 1;
                            if (ram_bad < 6) $display("VIOLATION c64ram: wrote %h to %h, expected %h to %h at %.1f", D, A, exp_data, exp_addr, $realtime);
                        end
                    end
                end else if (RW === 1'b1 && A[15:8] !== 8'hDE && A[15:8] !== 8'hDF && ^A !== 1'bx) begin
                    // RAM answers a read. With BA low the answer is made wrong on purpose: that is
                    // what the PLA does to a read from the I/O area, and here it is done to every
                    // read, so that any read the cartridge accepts from such a cycle shows up.
                    rd <= #(60) (ba ? c64ram[A] : ~c64ram[A]); rd_en <= #(60) 1'b1;
                end
            end
            begin
                // The CPU holds address and R/W for t_ha after PHI2 falls (6510: 10 ns at least),
                // then the bus goes to the VIC, whose address appears t_vica later.
                // AEC itself falls from 35 ns before to 20 ns after PHI2 does (facts_c64.md, A).
                #(CYC - 40);
                aec <= #(40 + t_aecf) 1'b0;
                #(39);
                ca_en <= #(1 + t_ha) 1'b0; crw_en <= #(1 + t_ha) 1'b0;
                va <= #(1 + t_ha + t_vica) (16'hF000 | ($urandom & 16'h0FFF)); va_en <= #(1 + t_ha + t_vica) 1'b1;
            end
            begin #(CYC); end
        join
    end

    task cpu(input [15:0] a, input rw, input [7:0] d);
        begin q_addr[q_tail] = a; q_rw[q_tail] = rw; q_data[q_tail] = d; q_tail = (q_tail + 1) % 4096; end
    endtask
    task cpu_wait; begin while (q_head != q_tail) @(negedge phi2); @(negedge phi2); end endtask

    // ----------------------------------------------------- ESP32 side
    // Follows firmware/core/bus.c (rev D protocol).
    reg [7:0] md_o; reg md_en;
    reg stb_lo, stb_hi, stb_d, stb_cfg, stb_bank, arm, freq, rel, td_oe_n, ta_oe_n, btn_oe_n, rst_out;
    reg esp_on;
    assign MD = md_en ? md_o : 8'bz;
    assign STB_LO = esp_on ? stb_lo : 1'bz, STB_HI = esp_on ? stb_hi : 1'bz, STB_D = esp_on ? stb_d : 1'bz;
    assign STB_CFG = esp_on ? stb_cfg : 1'bz, STB_BANK = esp_on ? stb_bank : 1'bz, E_ARM = esp_on ? arm : 1'bz;
    assign E_FREQ = esp_on ? freq : 1'bz, E_REL = esp_on ? rel : 1'bz, TD_OE_N = esp_on ? td_oe_n : 1'bz, TA_OE_N = esp_on ? ta_oe_n : 1'bz;
    assign BTN_OE_N = esp_on ? btn_oe_n : 1'bz, RST_OUT = esp_on ? rst_out : 1'bz;
    reg [7:0] cfg_now; reg [15:0] addr_now; reg addr_known;
    integer fw_timeouts, sync_events;

    task op; begin #(OP * (0.8 + ($urandom % 400) / 1000.0)); end endtask
    task md_put(input [7:0] v); begin op; md_o = v; md_en = 1; end endtask
    task p_lo; begin op; stb_lo = 1; #40; op; stb_lo = 0; end endtask
    task p_hi; begin op; stb_hi = 1; #40; op; stb_hi = 0; end endtask
    task p_d; begin op; stb_d = 1; #40; op; stb_d = 0; end endtask
    task set_cfg(input [7:0] v); begin md_put(v); op; stb_cfg = 1; #40; op; stb_cfg = 0; cfg_now = v; end endtask
    task set_bank(input [7:0] v); begin md_put(v); op; stb_bank = 1; #40; op; stb_bank = 0; end endtask
    task idle;                                      // no request waiting or running
        integer n;
        begin
            n = 0; op;
            while ((S_VALID !== 1'b0 || S_WRQ !== 1'b0) && n < 200000) begin op; n = n + 1; end
            if (n >= 200000) fw_timeouts = fw_timeouts + 1;
        end
    endtask
    task set_addr(input [15:0] a);
        begin
            if (!addr_known || a[15:8] !== addr_now[15:8]) begin
                md_put(0); p_lo; md_put(a[15:8]); p_hi; md_put(a[7:0]); p_lo;
            end else if (a[7:0] !== addr_now[7:0]) begin md_put(a[7:0]); p_lo; end
            addr_now = a; addr_known = 1;
        end
    endtask
    task fw_init;
        begin
            esp_on = 1; stb_lo = 0; stb_hi = 0; stb_d = 0; stb_cfg = 0; stb_bank = 0; arm = 0; freq = 0; rel = 0;
            td_oe_n = 1; ta_oe_n = 1; btn_oe_n = 1; rst_out = 0; md_en = 1; md_o = 0;
            set_cfg(8'h00); set_bank(8'h00);
            addr_known = 0; set_addr(16'h00FF);
        end
    endtask
    task fw_write(input [15:0] a, input [7:0] d);
        begin idle; set_addr(a); md_put(d); exp_addr = a; exp_data = d; exp_valid = 1; p_d; end
    endtask
    task md_get(input integer which, output [7:0] v);     // 0: data capture, 1: address capture
        begin
            op; md_en = 0;
            op; if (which == 0) td_oe_n = 0; else ta_oe_n = 0;
            #30; op; v = MD;
            op; td_oe_n = 1; ta_oe_n = 1;
            op; md_en = 1;
        end
    endtask
    task fw_read(input [15:0] a, output [7:0] d);         // needs RDMODE set
        begin idle; set_addr(a); p_d; idle; #60; md_get(0, d); end
    endtask
    task fw_wait_grant;
        integer n;
        begin n = 0; op; while (S_NDMA !== 1'b0 && n < 400000) begin op; n = n + 1; end
              if (n >= 400000) fw_timeouts = fw_timeouts + 1; end
    endtask
    task fw_request; begin op; freq = 1; fw_wait_grant; op; freq = 0; end endtask
    task fw_release;
        integer n;
        begin
            idle; exp_valid = 0; op; rel = 1; p_d;
            n = 0; op; while (S_NDMA !== 1'b1 && n < 200000) begin op; n = n + 1; end
            if (n >= 200000) fw_timeouts = fw_timeouts + 1;
            op; rel = 0;
        end
    endtask

    // How long the cartridge's address latches and the VIC both drive the bus at the end of a cycle
    real t_vic_on, overlap_max;
    initial begin t_vic_on = 0; overlap_max = 0; end
    always @(posedge va_en) t_vic_on = $realtime;
    always @(posedge dut.nAEN) if (va_en && $realtime > 1000 && $realtime - t_vic_on + 11.5 > overlap_max) overlap_max = $realtime - t_vic_on + 11.5;

    // -------------------------------------------------------- scenario
    reg [7:0] got, ta, td, want;
    integer bad_rom, bad_io, bad_read, bad_trap, bad_cpu_io, n, kind, grants, grants0;
    initial grants = 0;
    always @(negedge nDMA) grants = grants + 1;
    always @(nRESET) c64_reset = (nRESET === 1'b0);
    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
        if (!$value$plusargs("corner=%d", corner)) corner = 1;
        k = seed; k = $urandom(k);
        CYC = 1015.0; HI = rr(480, 507);
        t_aec = rr(5, 35);              // the VIC lets go of the bus this long before PHI2 rises
        t_ads = rr(50, 90);             // CPU address and R/W valid after PHI2 rises
        t_mds = rr(120, 200);           // CPU write data valid
        t_hd = rr(10, 30);              // write data hold after PHI2 falls
        t_ha = rr(10, 30);              // address and R/W hold after PHI2 falls
        t_p1 = rr(18, 60);              // PLA
        t_p2 = rr(12, 50);              // the 74LS139 stages behind it
        t_aecf = rr(-35, 20);           // AEC falls, relative to PHI2 falling
        // for margin sweeps: +io_release=N puts the end of /IO1 and /IO2 exactly N ns after PHI2 falls (negative: before)
        if ($value$plusargs("io_release=%f", io_release)) begin t_p1 = 18; t_p2 = 12; t_aecf = io_release - 30; end
        t_vica = rr(5, 30);             // VIC address appears after AEC falls
        t_ras = rr(100, 145);           // RAM row address latched, after PHI2 rises
        t_cas_cpu = rr(155, 205);       // RAM write strobe in the CPU half, after PHI2 rises
        if (t_mds > t_cas_cpu - 10) t_mds = t_cas_cpu - 10;     // (a real machine's CPU has its data there in time)
        t_cas_vic_min = 170; t_cas_vic_max = 230;       // ... in the VIC half, after PHI2 falls
        t_rw_rise = rr(60, 130);        // R/W pull-up into the line's capacitance, to a valid high
                                        // (bounded so that the C64's own writes are safe, as they are in reality)
        OP = rr(12, 60);                // one ESP32 pin operation
        for (i = 0; i < 65536; i = i + 1) c64ram[i] = $urandom;
        errors = 0; q_head = 0; q_tail = 0; lost_writes = 0; cpu_cycles = 0; cpu_on = 0; c64_reset = 0;
        stray_certain = 0; stray_possible = 0; ram_writes = 0; ram_bad = 0; exp_valid = 0; fw_timeouts = 0; sync_events = 0;
        ca_en = 0; va_en = 0; cd_en = 0; rd_en = 0; crw_en = 0; io1 = 1; io2 = 1; ba = 1; aec = 0; esp_on = 0; md_en = 0;
        bad_rom = 0; bad_io = 0; bad_read = 0; bad_trap = 0; bad_cpu_io = 0;
        started = 1;
        #5000;
        fw_init;

        // 1. C64 in reset: ask for the bus, write C64 RAM, read it back
        op; rst_out = 1;
        #3000 fw_request;
        for (i = 0; i < 48; i = i + 1) fw_write(16'hC000 + i * 5, (i * 37 + 11) & 8'hFF);
        idle; exp_valid = 0;
        // ... once more with the video chip stopping the CPU at random: writes must still
        // land, and no read may be taken from a cycle in which BA was low
        ba_play = 1;
        for (i = 0; i < 96; i = i + 1) fw_write(16'hC400 + i * 3, (i * 29 + 3) & 8'hFF);
        idle; exp_valid = 0;
        set_cfg(8'h40);                                 // read mode
        for (i = 0; i < 96; i = i + 1) begin
            fw_read(16'hC400 + i * 3, got);
            want = (i * 29 + 3) & 8'hFF;
            if (got !== want) begin bad_read = bad_read + 1; if (bad_read < 4) $display("VIOLATION read-back with BA active: %h, expected %h (read %0d, at %.1f)", got, want, i, $realtime); end
        end
        ba_play = 0; idle; wait (ba === 1'b1); repeat (3) @(negedge phi2);
        for (i = 0; i < 48; i = i + 1) begin
            fw_read(16'hC000 + i * 5, got);
            if (got !== ((i * 37 + 11) & 8'hFF)) begin bad_read = bad_read + 1; if (bad_read < 4) $display("VIOLATION read-back: %h at %h, expected %h", got, 16'hC000 + i * 5, (i * 37 + 11) & 8'hFF); end
        end
        // 2. the two ROM RAMs
        idle; set_cfg(8'h10); set_bank(8'h05);
        for (i = 0; i < 32; i = i + 1) fw_write(16'h8000 + i * 3, (i * 13 + 5) & 8'hFF);
        idle; exp_valid = 0; set_bank(8'h06);
        for (i = 0; i < 32; i = i + 1) fw_write(16'h9F00 + i, (i * 7 + 1) & 8'hFF);
        idle; exp_valid = 0; set_cfg(8'h20); set_bank(8'h07);
        for (i = 0; i < 32; i = i + 1) fw_write(16'hA100 + i, (i * 9 + 2) & 8'hFF);
        idle; exp_valid = 0; set_cfg(8'h00);
        for (i = 0; i < 32; i = i + 1) begin
            if (dut.U17.m.mem[5 * 8192 + i * 3] !== ((i * 13 + 5) & 8'hFF)) bad_rom = bad_rom + 1;
            if (dut.U17.m.mem[6 * 8192 + 16'h1F00 + i] !== ((i * 7 + 1) & 8'hFF)) bad_rom = bad_rom + 1;
            if (dut.U18.m.mem[7 * 8192 + 16'h0100 + i] !== ((i * 9 + 2) & 8'hFF)) bad_rom = bad_rom + 1;
        end
        // 3. the I/O RAM, written by the cartridge
        set_bank(8'h00);
        for (i = 0; i < 32; i = i + 1) fw_write(16'hDE40 + i, (i * 3 + 9) & 8'hFF);
        idle; exp_valid = 0;
        for (i = 0; i < 32; i = i + 1) if (dut.U19.m.mem[16'h040 + i] !== ((i * 3 + 9) & 8'hFF)) bad_io = bad_io + 1;
        set_addr(16'h00FF);
        fw_release;
        op; rst_out = 0; cpu_on = 1;
        #3000;

        // 4. the C64 writes the I/O RAM itself, traps off
        for (i = 0; i < 64; i = i + 1) begin
            cpu(16'h1000 + i, 1, 0);
            cpu(16'hDE80 + i, 0, (i * 5 + 3) & 8'hFF);
            cpu(16'h0400 + i * 7, 0, i);                 // an ordinary write right after
        end
        cpu_wait;
        for (i = 0; i < 64; i = i + 1) if (dut.U19.m.mem[16'h080 + i] !== ((i * 5 + 3) & 8'hFF)) bad_cpu_io = bad_cpu_io + 1;
        for (i = 0; i < 32; i = i + 1) if (dut.U19.m.mem[16'h040 + i] !== ((i * 3 + 9) & 8'hFF)) bad_io = bad_io + 1;

        // 5. traps: the C64 touches a register the way real instructions do,
        //    the ESP32 reads what happened, the bus goes back
        set_bank(8'h80); op; arm = 1;
        grants0 = grants;
        for (i = 0; i < 90; i = i + 1) begin
            kind = i % 3;
            want = (i * 11 + 7) & 8'hFF;
            cpu(16'h2000 + i, 1, 0);
            cpu(16'hD012, 1, 0); cpu(16'hDC0D, 1, 0);                       // other I/O chips: no trap, whatever the VIC's address does next
            if (kind == 1) cpu(16'hDE00 + (i & 63), 1, 0);                  // indexed store: dummy read first
            if (kind == 2) begin                                            // INC and friends: read, write old, write new
                cpu(16'hDE00 + (i & 63), 1, 0);
                cpu(16'hDE00 + (i & 63), 0, want ^ 8'hFF);
            end
            cpu(16'hDE00 + (i & 63), 0, want);
            cpu(16'h2100, 1, 0); cpu(16'h2101, 1, 0);                       // next instruction: fetch, operand
            cpu(16'h0600 + i, 0, i);                                        // ... and a write that must not be lost
            fw_wait_grant;
            md_get(1, ta); md_get(0, td);
            // MD7..MD0 = A0 A1 A2 A3 A4 A5 A8 R/W
            if ({ta[2], ta[3], ta[4], ta[5], ta[6], ta[7]} !== (i & 63) || ta[1] !== 1'b0 || ta[0] !== 1'b0 || td !== want) begin
                bad_trap = bad_trap + 1;
                if (bad_trap < 6) $display("VIOLATION trap capture (kind %0d): address bits %b data %h, expected register %0d data %h", kind, ta, td, i & 63, want);
            end
            if (dut.U19.m.mem[i & 63] !== want) begin bad_cpu_io = bad_cpu_io + 1; end
            fw_release;
        end
        for (i = 0; i < 40; i = i + 1) cpu(16'hD000 + i, 1, 0);            // a run of I/O accesses with traps armed
        cpu_wait;
        if (grants - grants0 !== 90) begin
            bad_trap = bad_trap + 1;
            $display("VIOLATION traps: the bus was granted %0d times for 90 trapping accesses", grants - grants0);
        end
        for (i = 0; i < 90; i = i + 1) if (c64ram[16'h0600 + i] !== (i & 8'hFF)) lost_writes = lost_writes + 1;
        $display("RESULT seed %0d corner %0d: ram_writes %0d bad %0d, stray RAM writes certain %0d possible %0d, read-back bad %0d, ROM RAM bad %0d, I/O RAM bad %0d (C64-written %0d), trap captures bad %0d, CPU writes lost %0d, timeouts %0d, async samples %0d, address overlap with the VIC up to %0.0f ns; BA fell %0d times, false I/O selects %0d",
                 seed, corner, ram_writes, ram_bad, stray_certain, stray_possible, bad_read, bad_rom, bad_io, bad_cpu_io, bad_trap, lost_writes, fw_timeouts, sync_events, overlap_max, ba_falls, glitches);
        $finish;
    end
    initial begin #60000000 $display("RESULT seed %0d: TIMEOUT of the bench", seed); $finish; end
endmodule
