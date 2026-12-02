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
    real CYC, HI, t_ads, t_mds, t_hd, t_pla, t_aec, t_vica, t_cas_cpu, t_cas_vic_min, t_cas_vic_max, t_ras, t_rw_rise, OP;
    function real rr(input real lo, input real hi);
        rr = lo + (hi - lo) * ($urandom % 1001) / 1000.0;
    endfunction

    // ------------------------------------------------------ C64 side
    reg phi2, ba, aec;
    reg [15:0] ca, va; reg ca_en, va_en;
    reg [7:0] cd; reg cd_en;
    reg [7:0] rd; reg rd_en;                // C64 memory answering a read
    reg crw, crw_en;
    reg io1, io2, c64_reset;
    assign PHI2 = phi2, BA = ba;
    assign A = ca_en ? ca : 16'bz;
    assign A = va_en ? va : 16'bz;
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

    // address decoder: PLA and 74LS139, needs AEC high, no clock term
    wire sel1 = aec && (A[15:8] === 8'hDE), sel2 = aec && (A[15:8] === 8'hDF);
    always @(sel1) io1 <= #(t_pla) ~sel1;
    always @(sel2) io2 <= #(t_pla) ~sel2;

    // CPU program: one entry per cycle
    reg [15:0] q_addr [0:4095]; reg q_rw [0:4095]; reg [7:0] q_data [0:4095];
    integer q_head, q_tail, lost_writes, cpu_cycles;
    reg cpu_on;
    reg [7:0] c64ram [0:65535];
    integer stray_certain, stray_possible, ram_writes, ram_bad;
    reg [15:0] exp_addr; reg [7:0] exp_data; reg exp_valid;
    reg [15:0] a_at_ras;

    reg started;
    initial started = 0;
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
                    rd <= #(60) c64ram[A]; rd_en <= #(60) 1'b1;        // RAM answers a read
                end
            end
            begin
                #(CYC - t_aec);
                aec = 0; ca_en = 0; crw_en = 0;                        // AEC low: CPU address and R/W go high-impedance
                va <= #(t_vica) (16'hF000 | ($urandom & 16'h0FFF)); va_en <= #(t_vica) 1'b1;
            end
            begin #(CYC); end
        join
    end

    task cpu(input [15:0] a, input rw, input [7:0] d);
        begin q_addr[q_tail] = a; q_rw[q_tail] = rw; q_data[q_tail] = d; q_tail = (q_tail + 1) % 4096; end
    endtask
    task cpu_wait; begin while (q_head != q_tail) @(negedge phi2); @(negedge phi2); end endtask

    // ----------------------------------------------------- ESP32 side
    reg [7:0] md_o; reg md_en;
    reg stb_lo, stb_hi, stb_d, stb_cfg, stb_bank, keep, force_n, td_oe_n, ta_oe_n, btn_oe_n, rst_out_n;
    reg esp_on;
    assign MD = md_en ? md_o : 8'bz;
    assign STB_LO = esp_on ? stb_lo : 1'bz, STB_HI = esp_on ? stb_hi : 1'bz, STB_D = esp_on ? stb_d : 1'bz;
    assign STB_CFG = esp_on ? stb_cfg : 1'bz, STB_BANK = esp_on ? stb_bank : 1'bz, KEEP = esp_on ? keep : 1'bz;
    assign FORCE_N = esp_on ? force_n : 1'bz, TD_OE_N = esp_on ? td_oe_n : 1'bz, TA_OE_N = esp_on ? ta_oe_n : 1'bz;
    assign BTN_OE_N = esp_on ? btn_oe_n : 1'bz, RST_OUT_N = esp_on ? rst_out_n : 1'bz;
    reg [7:0] cfg_now; reg [15:0] addr_now; reg addr_known;
    integer fw_timeouts;

    task op; begin #(OP * (0.8 + ($urandom % 400) / 1000.0)); end endtask
    task md_put(input [7:0] v); begin op; md_o = v; md_en = 1; end endtask
    task p_lo; begin op; stb_lo = 1; op; stb_lo = 0; end endtask
    task p_hi; begin op; stb_hi = 1; op; stb_hi = 0; end endtask
    task p_d; begin op; stb_d = 1; op; stb_d = 0; end endtask
    task set_cfg(input [7:0] v); begin md_put(v); op; stb_cfg = 1; op; stb_cfg = 0; cfg_now = v; end endtask
    task set_bank(input [7:0] v); begin md_put(v); op; stb_bank = 1; op; stb_bank = 0; end endtask
    task wait_st(input [1:0] mask, input [1:0] want);       // {VALID, PHI2}
        integer n;
        begin
            n = 0; op;
            while (({S_VALID, S_PHI2} & mask) !== want && n < 100000) begin op; n = n + 1; end
            if (n >= 100000) fw_timeouts = fw_timeouts + 1;
        end
    endtask
    task cycle_done; wait_st(2'b11, 2'b00); endtask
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
            esp_on = 1; stb_lo = 0; stb_hi = 0; stb_d = 0; stb_cfg = 0; stb_bank = 0; keep = 0;
            force_n = 1; td_oe_n = 1; ta_oe_n = 1; btn_oe_n = 1; rst_out_n = 1; md_en = 1; md_o = 0;
            p_d;                                    // clears the byte-waiting flag (KEEP is low)
            set_cfg(8'hB0); set_bank(8'h80);        // nWL nWH nTRAP2, nTRAP1
            addr_known = 0; set_addr(16'h00FF);
        end
    endtask
    task fw_write(input [15:0] a, input [7:0] d);
        begin cycle_done; set_addr(a); md_put(d); exp_addr = a; exp_data = d; exp_valid = 1; p_d; end
    endtask
    task md_get(input integer which, output [7:0] v);     // 0: data capture, 1: address capture
        begin
            op; md_en = 0;
            op; if (which == 0) td_oe_n = 0; else ta_oe_n = 0;
            op; v = MD;
            op; td_oe_n = 1; ta_oe_n = 1;
            op; md_en = 1;
        end
    endtask
    task fw_read(input [15:0] a, output [7:0] d);
        begin
            wait_st(2'b01, 2'b00); set_addr(a);
            wait_st(2'b01, 2'b01); wait_st(2'b01, 2'b00);
            md_get(0, d);
        end
    endtask
    task fw_release;
        integer n;
        begin
            cycle_done; exp_valid = 0; op; keep = 0;
            n = 0; op; while (S_GRANT !== 1'b0 && n < 100000) begin op; n = n + 1; end
            if (n >= 100000) fw_timeouts = fw_timeouts + 1;
        end
    endtask
    task fw_wait_grant;
        integer n;
        begin n = 0; op; while (S_GRANT !== 1'b1 && n < 200000) begin op; n = n + 1; end
              if (n >= 200000) fw_timeouts = fw_timeouts + 1; end
    endtask

    // -------------------------------------------------------- scenario
    reg [7:0] got, ta, td;
    integer bad_rom, bad_io, bad_read, bad_trap, bad_cpu_io, n;
    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
        if (!$value$plusargs("corner=%d", corner)) corner = 1;
        k = seed; k = $urandom(k);
        CYC = 1015.0; HI = rr(480, 507);
        t_aec = rr(5, 35);              // AEC edges lead PHI2 at the port
        t_ads = rr(50, 90);             // CPU address and R/W valid after PHI2 rises
        t_mds = rr(120, 200);           // CPU write data valid
        t_hd = rr(10, 30);              // write data hold after PHI2 falls
        t_pla = rr(50, 130);            // PLA plus two 74LS139 stages
        t_vica = rr(5, 30);             // VIC address appears after AEC falls
        t_ras = rr(100, 145);           // RAM row address latched, after PHI2 rises
        t_cas_cpu = rr(155, 205);       // RAM write strobe in the CPU half, after PHI2 rises
        t_cas_vic_min = 170; t_cas_vic_max = 230;       // ... in the VIC half, after PHI2 falls
        t_rw_rise = rr(60, 175);        // R/W pull-up into the line's capacitance, to a valid high
        OP = rr(25, 60);                // one ESP32 pin operation
        errors = 0; q_head = 0; q_tail = 0; lost_writes = 0; cpu_cycles = 0; cpu_on = 0; c64_reset = 1;
        stray_certain = 0; stray_possible = 0; ram_writes = 0; ram_bad = 0; exp_valid = 0; fw_timeouts = 0;
        ca_en = 0; va_en = 0; cd_en = 0; rd_en = 0; crw_en = 0; io1 = 1; io2 = 1; ba = 1; aec = 0; esp_on = 0; md_en = 0;
        bad_rom = 0; bad_io = 0; bad_read = 0; bad_trap = 0; bad_cpu_io = 0;
        started = 1;
        #5000;
        fw_init;

        // 1. C64 in reset: take the bus, write C64 RAM, read it back
        op; keep = 1; op; force_n = 0; op; force_n = 1;
        fw_wait_grant;
        for (i = 0; i < 48; i = i + 1) fw_write(16'hC000 + i * 5, (i * 37 + 11) & 8'hFF);
        cycle_done; exp_valid = 0;
        set_cfg(8'hF0);                                 // read mode
        for (i = 0; i < 48; i = i + 1) begin
            fw_read(16'hC000 + i * 5, got);
            if (got !== ((i * 37 + 11) & 8'hFF)) begin bad_read = bad_read + 1; if (bad_read < 4) $display("VIOLATION read-back: %h at %h, expected %h", got, 16'hC000 + i * 5, (i * 37 + 11) & 8'hFF); end
        end
        // 2. the ROML RAM, two banks
        set_cfg(8'hA0); set_bank(8'h85);
        for (i = 0; i < 32; i = i + 1) fw_write(16'h8000 + i * 3, (i * 13 + 5) & 8'hFF);
        cycle_done; exp_valid = 0; set_bank(8'h86);
        for (i = 0; i < 32; i = i + 1) fw_write(16'h9F00 + i, (i * 7 + 1) & 8'hFF);
        cycle_done; exp_valid = 0; set_cfg(8'hB0);
        for (i = 0; i < 32; i = i + 1) begin
            if (dut.U17.m.mem[5 * 8192 + i * 3] !== ((i * 13 + 5) & 8'hFF)) bad_rom = bad_rom + 1;
            if (dut.U17.m.mem[6 * 8192 + 16'h1F00 + i] !== ((i * 7 + 1) & 8'hFF)) bad_rom = bad_rom + 1;
        end
        // 3. the I/O RAM, written by the cartridge
        set_bank(8'h80);
        for (i = 0; i < 32; i = i + 1) fw_write(16'hDE40 + i, (i * 3 + 9) & 8'hFF);
        cycle_done; exp_valid = 0;
        for (i = 0; i < 32; i = i + 1) if (dut.U19.m.mem[16'h040 + i] !== ((i * 3 + 9) & 8'hFF)) bad_io = bad_io + 1;
        set_addr(16'h00FF);
        fw_release;
        c64_reset = 0; cpu_on = 1;

        // 4. the C64 writes the I/O RAM itself, traps off
        for (i = 0; i < 64; i = i + 1) begin
            cpu(16'h1000 + i, 1, 0);
            cpu(16'hDE80 + i, 0, (i * 5 + 3) & 8'hFF);
            cpu(16'h0400 + i * 7, 0, i);                 // an ordinary write right after
        end
        cpu_wait;
        for (i = 0; i < 64; i = i + 1) if (dut.U19.m.mem[16'h080 + i] !== ((i * 5 + 3) & 8'hFF)) bad_cpu_io = bad_cpu_io + 1;
        for (i = 0; i < 32; i = i + 1) if (dut.U19.m.mem[16'h040 + i] !== ((i * 3 + 9) & 8'hFF)) bad_io = bad_io + 1;

        // 5. traps: the C64 writes a register, the ESP32 reads what happened
        set_bank(8'h00); op; keep = 1;
        for (i = 0; i < 60; i = i + 1) begin
            cpu(16'h2000 + i, 1, 0);
            cpu(16'hDE00 + (i & 63), 0, (i * 11 + 7) & 8'hFF);
            cpu(16'h2100, 1, 0); cpu(16'h2101, 1, 0);
            fw_wait_grant;
            md_get(1, ta); md_get(0, td);
            // MD7..MD0 = A0 A1 A2 A3 A4 A5 A8 R/W
            if ({ta[2], ta[3], ta[4], ta[5], ta[6], ta[7]} !== (i & 63) || ta[1] !== 1'b0 || ta[0] !== 1'b0 || td !== ((i * 11 + 7) & 8'hFF)) begin
                bad_trap = bad_trap + 1;
                if (bad_trap < 4) $display("VIOLATION trap capture: address bits %b data %h, expected register %0d data %h", ta, td, i & 63, (i * 11 + 7) & 8'hFF);
            end
            fw_release; op; keep = 1;
        end
        cpu_wait;
        $display("RESULT seed %0d corner %0d: ram_writes %0d bad %0d, stray RAM writes certain %0d possible %0d, read-back bad %0d, ROM RAM bad %0d, I/O RAM bad %0d (C64-written %0d), trap captures bad %0d, CPU writes lost %0d, timeouts %0d",
                 seed, corner, ram_writes, ram_bad, stray_certain, stray_possible, bad_read, bad_rom, bad_io, bad_cpu_io, bad_trap, lost_writes, fw_timeouts);
        $finish;
    end
    initial begin #40000000 $display("RESULT seed %0d: TIMEOUT of the bench", seed); $finish; end
endmodule
