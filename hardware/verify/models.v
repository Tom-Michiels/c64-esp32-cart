// Chip models for the nanosecond timing bench. One module per chip type,
// ports p1..pN are the physical pins. Delays are picked per instance
// between the datasheet minimum and maximum (facts_chips.md):
//   +corner=0  all minimum    +corner=1  all maximum    +corner=2  random per instance
// Set-up, hold, recovery and pulse-width violations print a line starting
// with "VIOLATION" and make the affected outputs unknown.
`timescale 1ns/1ps

module delay_pick;                  // shared helper: one delay between min and max
    integer corner, seed;
    initial begin
        if (!$value$plusargs("corner=%d", corner)) corner = 1;
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
    end
    function real pick(input real tmin, input real tmax);
        begin
            if (corner == 0) pick = tmin;
            else if (corner == 1) pick = tmax;
            else pick = tmin + (tmax - tmin) * ($urandom(seed) % 1001) / 1000.0;
        end
    endfunction
endmodule

// ---------------------------------------------------------------- gates
module gate2 #(parameter KIND = 0, parameter real TMIN = 1, parameter real TMAX = 9) (input a, input b, output reg y);
    real d;
    initial begin #0.001 d = delay_pick.pick(TMIN, TMAX); end
    wire f = (KIND == 0) ? ~(a & b) : (KIND == 1) ? (a & b) : (a | b);
    always @(f) y <= #(d) f;
endmodule

module quad_gate #(parameter KIND = 0, parameter real TMIN = 1, parameter real TMAX = 9)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7,
     inout p8, inout p9, inout p10, inout p11, inout p12, inout p13, inout p14);
    wire y1, y2, y3, y4;
    gate2 #(KIND, TMIN, TMAX) g1(p1, p2, y1), g2(p4, p5, y2), g3(p9, p10, y3), g4(p12, p13, y4);
    assign p3 = y1, p6 = y2, p8 = y3, p11 = y4;
endmodule

// --------------------------------------------- 74x125 / 74x126 buffers
module tribuf #(parameter ACTIVE = 0, parameter real PD_MIN = 3, parameter real PD_MAX = 25,
                parameter real EN_MIN = 3, parameter real EN_MAX = 35, parameter real DIS_MIN = 3, parameter real DIS_MAX = 33)
    (input oe, input a, output y);
    real dp, de, dd;
    reg en, v;
    initial begin en = 0; #0.001 dp = delay_pick.pick(PD_MIN, PD_MAX); de = delay_pick.pick(EN_MIN, EN_MAX); dd = delay_pick.pick(DIS_MIN, DIS_MAX); end
    wire on = (oe === ACTIVE[0]);
    wire unk = (oe === 1'bx) || (oe === 1'bz);
    always @(a) v <= #(dp) a;
    always @(on or unk) if (unk) en <= 1'bx; else if (on) en <= #(de) 1'b1; else en <= #(dd) 1'b0;
    assign y = (en === 1'b1) ? v : (en === 1'b0) ? 1'bz : 1'bx;
endmodule

module quad_tribuf #(parameter ACTIVE = 0, parameter real PD_MIN = 3, parameter real PD_MAX = 25,
                     parameter real EN_MIN = 3, parameter real EN_MAX = 35, parameter real DIS_MIN = 3, parameter real DIS_MAX = 33)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7,
     inout p8, inout p9, inout p10, inout p11, inout p12, inout p13, inout p14);
    tribuf #(ACTIVE, PD_MIN, PD_MAX, EN_MIN, EN_MAX, DIS_MIN, DIS_MAX) b1(p1, p2, p3), b2(p4, p5, p6), b3(p10, p9, p8), b4(p13, p12, p11);
endmodule

// ------------------------------------------------------- 74x74 flip-flop
module dff #(parameter real PD_MIN = 1, parameter real PD_MAX = 10, parameter real AS_MIN = 1, parameter real AS_MAX = 13,
             parameter real TSU = 5, parameter real TH = 0.5, parameter real TREC = 3.5, parameter real TW = 5)
    (input clr_n, input d, input clk, input pre_n, output q, output qn);
    real dp, da, t_d, t_clk, t_async;
    reg s, both;
    initial begin
        s = $urandom & 1; both = 0; t_d = -1000; t_clk = -1000; t_async = -1000;
        #0.001 dp = delay_pick.pick(PD_MIN, PD_MAX); da = delay_pick.pick(AS_MIN, AS_MAX);
    end
    always @(d) begin
        if ($realtime - t_clk < TH && clr_n === 1'b1 && pre_n === 1'b1 && $realtime > 100) begin
            $display("VIOLATION %m hold: D changed %.1f ns after the clock at %.1f", $realtime - t_clk, $realtime);
            s <= 1'bx;
        end
        t_d = $realtime;
    end
    always @(posedge clk) begin
        t_clk = $realtime;
        if (clr_n === 1'b1 && pre_n === 1'b1) begin
            if ($realtime - t_d < TSU && $realtime > 100) begin
                $display("VIOLATION %m set-up: D changed %.1f ns before the clock at %.1f", $realtime - t_d, $realtime);
                s <= #(dp) 1'bx;
            end else if ($realtime - t_async < TREC && $realtime > 100) begin
                $display("VIOLATION %m recovery: clear/preset released %.1f ns before the clock at %.1f", $realtime - t_async, $realtime);
                s <= #(dp) 1'bx;
            end else s <= #(dp) d;
        end
    end
    always @(clr_n or pre_n) begin
        if (clr_n === 1'b1 && pre_n === 1'b1) t_async = $realtime;
        if (clr_n === 1'b0 && pre_n === 1'b0) both <= #(da) 1'b1;
        else begin
            both <= #(da) 1'b0;
            if (clr_n === 1'b0) s <= #(da) 1'b0;
            else if (pre_n === 1'b0) s <= #(da) 1'b1;
            else if (clr_n !== 1'b1 || pre_n !== 1'b1) s <= #(da) 1'bx;
        end
    end
    assign q = both ? 1'b1 : s;
    assign qn = both ? 1'b1 : ~s;
endmodule

module dual_dff #(parameter real PD_MIN = 1, parameter real PD_MAX = 10, parameter real AS_MIN = 1, parameter real AS_MAX = 13,
                  parameter real TSU = 5, parameter real TH = 0.5, parameter real TREC = 3.5)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7,
     inout p8, inout p9, inout p10, inout p11, inout p12, inout p13, inout p14);
    dff #(PD_MIN, PD_MAX, AS_MIN, AS_MAX, TSU, TH, TREC) f1(p1, p2, p3, p4, p5, p6), f2(p13, p12, p11, p10, p9, p8);
endmodule

// ----------------------------------------- 74x574 register / 74x573 latch
module octal #(parameter LATCH = 0, parameter real PD_MIN = 3, parameter real PD_MAX = 45,
               parameter real EN_MIN = 3, parameter real EN_MAX = 38, parameter real DIS_MIN = 3, parameter real DIS_MAX = 38,
               parameter real TSU = 25, parameter real TH = 5)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7, inout p8, inout p9, inout p10,
     inout p11, inout p12, inout p13, inout p14, inout p15, inout p16, inout p17, inout p18, inout p19, inout p20);
    wire [7:0] d = {p9, p8, p7, p6, p5, p4, p3, p2};
    wire oe_n = p1, clk = p11;
    real dp, de, dd, t_d, t_clk;
    reg [7:0] s, qv;
    reg en;
    initial begin
        s = $urandom; qv = s; en = 0; t_d = -1000; t_clk = -1000;
        #0.001 dp = delay_pick.pick(PD_MIN, PD_MAX); de = delay_pick.pick(EN_MIN, EN_MAX); dd = delay_pick.pick(DIS_MIN, DIS_MAX);
    end
    always @(d) begin
        if (LATCH == 0 && $realtime - t_clk < TH && $realtime > 100) begin
            $display("VIOLATION %m hold: data changed %.1f ns after the clock at %.1f", $realtime - t_clk, $realtime);
            s <= 8'bx;
        end
        t_d = $realtime;
        if (LATCH == 1 && clk === 1'b1) s <= d;
    end
    always @(posedge clk) if (LATCH == 0) begin
        t_clk = $realtime;
        if ($realtime - t_d < TSU && $realtime > 100) begin
            $display("VIOLATION %m set-up: data changed %.1f ns before the clock at %.1f", $realtime - t_d, $realtime);
            s <= 8'bx;
        end else s <= d;
    end
    always @(clk) if (LATCH == 1) begin
        if (clk === 1'b1) s <= d;
        else if (clk === 1'b0) begin
            t_clk = $realtime;
            if ($realtime - t_d < TSU && $realtime > 100) begin
                $display("VIOLATION %m set-up: data changed %.1f ns before the latch closed at %.1f", $realtime - t_d, $realtime);
                s <= 8'bx;
            end
        end else s <= 8'bx;
    end
    always @(s) qv <= #(dp) s;
    always @(oe_n) if (oe_n === 1'b0) en <= #(de) 1'b1; else if (oe_n === 1'b1) en <= #(dd) 1'b0; else en <= 1'bx;
    wire [7:0] q = (en === 1'b1) ? qv : (en === 1'b0) ? 8'bz : 8'bx;
    assign {p12, p13, p14, p15, p16, p17, p18, p19} = q;       // Q8..Q1 = pins 12..19
endmodule

// ------------------------------------------------------------ 74x273
module reg273 #(parameter real PD_MIN = 3, parameter real PD_MAX = 42, parameter real TSU = 25, parameter real TH = 3, parameter real TREC = 25)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7, inout p8, inout p9, inout p10,
     inout p11, inout p12, inout p13, inout p14, inout p15, inout p16, inout p17, inout p18, inout p19, inout p20);
    wire [7:0] d = {p18, p17, p14, p13, p8, p7, p4, p3};
    wire mr_n = p1, clk = p11;
    real dp, t_d, t_mr;
    reg [7:0] s;
    initial begin s = $urandom; t_d = -1000; t_mr = -1000; #0.001 dp = delay_pick.pick(PD_MIN, PD_MAX); end
    always @(d) t_d = $realtime;
    always @(posedge mr_n) t_mr = $realtime;
    always @(mr_n) if (mr_n === 1'b0) s <= #(dp) 8'b0;
    always @(posedge clk) if (mr_n === 1'b1) begin
        if (($realtime - t_d < TSU || $realtime - t_mr < TREC) && $realtime > 100) begin
            $display("VIOLATION %m set-up or recovery at %.1f", $realtime);
            s <= #(dp) 8'bx;
        end else s <= #(dp) d;
    end
    assign {p19, p16, p15, p12, p9, p6, p5, p2} = s;
endmodule

// ------------------------------------------------------------ 74x244
module buf244 #(parameter real PD_MIN = 1, parameter real PD_MAX = 5.9, parameter real EN_MIN = 1, parameter real EN_MAX = 7.6,
                parameter real DIS_MIN = 1, parameter real DIS_MAX = 6.5)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7, inout p8, inout p9, inout p10,
     inout p11, inout p12, inout p13, inout p14, inout p15, inout p16, inout p17, inout p18, inout p19, inout p20);
    tribuf #(0, PD_MIN, PD_MAX, EN_MIN, EN_MAX, DIS_MIN, DIS_MAX)
        a1(p1, p2, p18), a2(p1, p4, p16), a3(p1, p6, p14), a4(p1, p8, p12),
        b1(p19, p11, p9), b2(p19, p13, p7), b3(p19, p15, p5), b4(p19, p17, p3);
endmodule

// ------------------------------------------------------------- SRAM
// AS6C4008-55 / AS6C62256-55 timing (identical): tAA 55, tACE 55, tOE 30,
// tCHZ/tOHZ 20; write: tAS 0, tAW 50, tWP 45, tWR 0, tDW 25, tDH 0, and
// "WE#, CE# must be high during all address transitions".
module sram #(parameter AW = 19)
    (input [AW-1:0] a, inout [7:0] dq, input ce_n, input oe_n, input we_n);
    reg [7:0] mem [0:(1<<AW)-1];
    reg [7:0] dout;
    reg drive;
    real t_a, t_wstart, t_dq, da, dz;
    integer writes, stray;
    reg [AW-1:0] a_at_start;
    wire writing = (ce_n === 1'b0) && (we_n === 1'b0);
    wire maybe = !writing && (ce_n !== 1'b1) && (we_n !== 1'b1);
    wire reading = (ce_n === 1'b0) && (oe_n === 1'b0) && (we_n === 1'b1);
    integer fill;
    initial begin
        for (fill = 0; fill < (1 << AW); fill = fill + 1) mem[fill] = $urandom;    // real memory powers up with some content
        drive = 0; writes = 0; stray = 0; t_a = -1000; t_wstart = -1000; t_dq = -1000;
        #0.001 da = delay_pick.pick(10, 55); dz = delay_pick.pick(2, 20);
    end
    always @(a) begin
        if (writing && $realtime > 100) begin
            stray = stray + 1;
            $display("VIOLATION %m: address changed %05x -> %05x during a write at %.1f (stray write)", a_at_start, a, $realtime);
            mem[a] = 8'bx;
        end
        t_a = $realtime;
    end
    always @(dq) t_dq = $realtime;
    always @(ce_n or we_n) begin
        #0.01;      // let both settle: only a level that really is unknown counts
        if ($realtime > 100 && ((we_n !== 1'b0 && we_n !== 1'b1 && ce_n !== 1'b1) || (ce_n !== 1'b0 && ce_n !== 1'b1 && we_n !== 1'b1)))
            $display("VIOLATION %m: write enable or chip select undefined at %.1f", $realtime);
    end
    always @(posedge writing) begin
        t_wstart = $realtime; a_at_start = a;
        if ($realtime - t_a < 0 && $realtime > 100) $display("VIOLATION %m: address set-up before write");
    end
    always @(negedge writing) if ($realtime > 100) begin
        writes = writes + 1;
        if ($realtime - t_wstart < 45) $display("VIOLATION %m: write pulse only %.1f ns (45 needed) at %.1f", $realtime - t_wstart, $realtime);
        if ($realtime - t_dq < 25) begin
            $display("VIOLATION %m: data valid only %.1f ns before the end of write (25 needed) at %.1f", $realtime - t_dq, $realtime);
            mem[a_at_start] = 8'bx;
        end else if (^a_at_start === 1'bx || ^dq === 1'bx) begin
            $display("VIOLATION %m: write with undefined address or data at %.1f", $realtime);
            if (^a_at_start !== 1'bx) mem[a_at_start] = 8'bx;
        end else mem[a_at_start] = dq;
    end
    always @(reading or a) begin
        if (reading) begin dout <= #(da) mem[a]; drive <= #(5) 1'b1; end
        else drive <= #(dz) 1'b0;
    end
    assign dq = drive ? dout : 8'bz;
endmodule

module sram512 (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7, inout p8, inout p9, inout p10,
                inout p11, inout p12, inout p13, inout p14, inout p15, inout p16, inout p17, inout p18, inout p19, inout p20,
                inout p21, inout p22, inout p23, inout p24, inout p25, inout p26, inout p27, inout p28, inout p29, inout p30,
                inout p31, inout p32);
    sram #(19) m(.a({p1, p30, p2, p31, p3, p28, p4, p25, p23, p26, p27, p5, p6, p7, p8, p9, p10, p11, p12}),
                 .dq({p21, p20, p19, p18, p17, p15, p14, p13}), .ce_n(p22), .oe_n(p24), .we_n(p29));
endmodule

module sram32 (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7, inout p8, inout p9, inout p10,
               inout p11, inout p12, inout p13, inout p14, inout p15, inout p16, inout p17, inout p18, inout p19, inout p20,
               inout p21, inout p22, inout p23, inout p24, inout p25, inout p26, inout p27, inout p28);
    sram #(15) m(.a({p1, p26, p2, p23, p21, p24, p25, p3, p4, p5, p6, p7, p8, p9, p10}),
                 .dq({p19, p18, p17, p16, p15, p13, p12, p11}), .ce_n(p20), .oe_n(p22), .we_n(p27));
endmodule

// ------------------------------------------------------- 74x14 hex inverter
module inv1 #(parameter real TMIN = 1, parameter real TMAX = 9) (input a, output reg y);
    real d;
    initial begin #0.001 d = delay_pick.pick(TMIN, TMAX); end
    always @(a) y <= #(d) ~a;
endmodule
module hex_inv #(parameter real TMIN = 1, parameter real TMAX = 9)
    (inout p1, inout p2, inout p3, inout p4, inout p5, inout p6, inout p7,
     inout p8, inout p9, inout p10, inout p11, inout p12, inout p13, inout p14);
    wire y1, y2, y3, y4, y5, y6;
    inv1 #(TMIN, TMAX) g1(p1, y1), g2(p3, y2), g3(p5, y3), g4(p9, y4), g5(p11, y5), g6(p13, y6);
    assign p2 = y1, p4 = y2, p6 = y3, p8 = y4, p10 = y5, p12 = y6;
endmodule

// A Schmitt inverter with CMOS thresholds (74HC1G14) behind an RC low-pass.
// Thresholds at 4.5 V (facts_gal.md): VT+ 1.7 to 3.15 V, VT- 1.35 to 2.75 V,
// so the input crossing takes 0.42 to 0.99 TAU on a rising edge and 0.60 to
// 1.31 TAU on a falling one; then the gate's own 2 to 25 ns.
module rc_schmitt #(parameter real TAU = 100) (input a, output reg y);
    real dr, df;
    initial begin
        y = 1;
        #0.001 dr = delay_pick.pick(0.42 * TAU + 2, 0.99 * TAU + 25); df = delay_pick.pick(0.60 * TAU + 2, 1.31 * TAU + 25);
    end
    always @(a) if (a === 1'b1) y <= #(dr) 1'b0; else if (a === 1'b0) y <= #(df) 1'b1; else y <= 1'bx;
endmodule
