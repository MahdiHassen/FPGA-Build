`timescale 1ns/1ps

module RWM_comparison_test;

parameter N = 10, M = 10;

reg clk;
reg rst_n;
reg RWM_enable;
reg rw;
reg clear;
reg pause;
reg GS_valid;
reg [7:0] data_in;

wire [7:0] data_out_orig1, data_out_bram1;
wire [7:0] data_out_orig2, data_out_bram2;
wire RWM_valid_orig1, RWM_valid_bram1;
wire RWM_valid_orig2, RWM_valid_bram2;
wire RWM_done_orig1, RWM_done_bram1;
wire RWM_done_orig2, RWM_done_bram2;

reg [7:0] test_data[0:99];
integer i, errors;
reg test_failed;

RWM_1 #(.N(N), .M(M)) rwm1_orig (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .pause(pause),
    .data_in(data_in),
    .data_out(data_out_orig1),
    .RWM_valid(RWM_valid_orig1),
    .RWM_done(RWM_done_orig1)
);

RWM_1_BRAM #(.N(N), .M(M)) rwm1_bram (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .pause(pause),
    .data_in(data_in),
    .data_out(data_out_bram1),
    .RWM_valid(RWM_valid_bram1),
    .RWM_done(RWM_done_bram1)
);

RWM_2 #(.N(N), .M(M)) rwm2_orig (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .GS_valid(GS_valid),
    .data_in(data_in),
    .data_out(data_out_orig2),
    .RWM_valid(RWM_valid_orig2),
    .RWM_done(RWM_done_orig2)
);

RWM_2_BRAM #(.N(N), .M(M)) rwm2_bram (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .GS_valid(GS_valid),
    .data_in(data_in),
    .data_out(data_out_bram2),
    .RWM_valid(RWM_valid_bram2),
    .RWM_done(RWM_done_bram2)
);

initial begin
    clk = 0;
    forever #5 clk = ~clk;
end

initial begin
    $dumpfile("vcd/RWM_comparison_test.vcd");
    $dumpvars(0, RWM_comparison_test);
    
    for (i = 0; i < 100; i = i + 1) begin
        test_data[i] = $random % 256;
    end
    
    rst_n = 0;
    RWM_enable = 0;
    rw = 0;
    clear = 0;
    pause = 0;
    GS_valid = 0;
    data_in = 0;
    errors = 0;
    test_failed = 0;
    
    #20 rst_n = 1;
    
    $display("\n=== RWM_1 vs RWM_1_BRAM Comparison Test ===");
    $display("Testing Write Operation...");
    #10;
    RWM_enable = 1;
    rw = 1;
    
    for (i = 0; i < 3*N*M; i = i + 1) begin
        data_in = test_data[i % 100];
        @(posedge clk);
        
        if (RWM_done_orig1 != RWM_done_bram1) begin
            $display("ERROR at cycle %d: RWM_done mismatch - orig: %b, bram: %b", i, RWM_done_orig1, RWM_done_bram1);
            errors = errors + 1;
        end
    end
    
    wait(RWM_done_orig1 && RWM_done_bram1);
    $display("Write complete. Both modules signaled done.");
    
    RWM_enable = 0;
    #20;
    
    $display("Testing Read Operation...");
    RWM_enable = 1;
    rw = 0;
    
    @(posedge clk);
    @(posedge clk);
    
    i = 0;
    while (i < 3*N*M) begin
        @(posedge clk);
        
        if (RWM_valid_orig1 != RWM_valid_bram1) begin
            $display("ERROR: RWM_valid mismatch at cycle %d - orig: %b, bram: %b", i, RWM_valid_orig1, RWM_valid_bram1);
            errors = errors + 1;
        end
        
        if (RWM_valid_orig1 && RWM_valid_bram1) begin
            if (data_out_orig1 !== data_out_bram1) begin
                if (i > 0) begin
                    $display("ERROR: Data mismatch at address %d - orig: %h, bram: %h", i, data_out_orig1, data_out_bram1);
                    errors = errors + 1;
                end
            end
            i = i + 1;
        end
        
        if (RWM_done_orig1 != RWM_done_bram1) begin
            $display("ERROR: RWM_done mismatch during read - orig: %b, bram: %b", RWM_done_orig1, RWM_done_bram1);
            errors = errors + 1;
        end
    end
    
    wait(RWM_done_orig1 && RWM_done_bram1);
    $display("Read complete for RWM_1 comparison.");
    
    RWM_enable = 0;
    #50;
    
    $display("\n=== RWM_2 vs RWM_2_BRAM Comparison Test ===");
    $display("Testing Write with GS_valid...");
    RWM_enable = 1;
    rw = 1;
    
    i = 0;
    while (i < N*M) begin
        GS_valid = 1;
        data_in = test_data[i % 100];
        @(posedge clk);
        
        if (RWM_done_orig2 != RWM_done_bram2) begin
            $display("ERROR: RWM_done mismatch - orig: %b, bram: %b", RWM_done_orig2, RWM_done_bram2);
            errors = errors + 1;
        end
        
        if ($random % 10 == 0 && i < N*M - 10) begin
            GS_valid = 0;
            repeat(3) @(posedge clk);
        end
        
        i = i + 1;
    end
    
    GS_valid = 1;
    wait(RWM_done_orig2 && RWM_done_bram2);
    $display("Write complete for RWM_2.");
    
    RWM_enable = 0;
    GS_valid = 0;
    #20;
    
    $display("Testing Read Operation...");
    RWM_enable = 1;
    rw = 0;
    
    @(posedge clk);
    @(posedge clk);
    
    i = 0;
    while (i < N*M) begin
        @(posedge clk);
        
        if (RWM_valid_orig2 != RWM_valid_bram2) begin
            $display("ERROR: RWM_valid mismatch at cycle %d - orig: %b, bram: %b", i, RWM_valid_orig2, RWM_valid_bram2);
            errors = errors + 1;
        end
        
        if (RWM_valid_orig2 && RWM_valid_bram2) begin
            if (data_out_orig2 !== data_out_bram2) begin
                if (i > 0) begin
                    $display("ERROR: Data mismatch at address %d - orig: %h, bram: %h", i, data_out_orig2, data_out_bram2);
                    errors = errors + 1;
                end
            end
            i = i + 1;
        end
    end
    
    wait(RWM_done_orig2 && RWM_done_bram2);
    $display("Read complete for RWM_2 comparison.");
    
    RWM_enable = 0;
    #20;
    
    $display("\n=== Testing Clear Operation on All Modules ===");
    RWM_enable = 1;
    clear = 1;
    #10;
    clear = 0;
    
    wait(RWM_done_orig1 && RWM_done_bram1 && RWM_done_orig2 && RWM_done_bram2);
    $display("Clear operation complete on all modules.");
    
    #20;
    
    $display("\n=== Test Summary ===");
    if (errors == 0) begin
        $display("SUCCESS: All tests passed! BRAM modules are functionally identical to original modules.");
    end else begin
        $display("FAILURE: %d errors detected. BRAM modules differ from original.", errors);
    end
    
    #10 $finish;
end

initial begin
    #50000;
    $display("ERROR: Test timeout!");
    $finish;
end

endmodule