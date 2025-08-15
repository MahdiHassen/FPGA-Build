`timescale 1ns/1ps

module RWM_BRAM_quick_test;

reg clk;
reg rst_n;
reg RWM_enable;
reg rw;
reg clear;
reg pause;
reg [7:0] data_in;
reg [7:0] test_data[0:29];
integer i;

wire [7:0] data_out;
wire RWM_valid;
wire RWM_done;

RWM_1_BRAM #(.N(10), .M(10)) uut (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .pause(pause),
    .data_in(data_in),
    .data_out(data_out),
    .RWM_valid(RWM_valid),
    .RWM_done(RWM_done)
);

initial begin
    clk = 0;
    forever #5 clk = ~clk;
end

initial begin
    $dumpfile("vcd/RWM_BRAM_quick_test.vcd");
    $dumpvars(0, RWM_BRAM_quick_test);
    
    for (i = 0; i < 30; i = i + 1) begin
        test_data[i] = 8'hA0 + i;
    end
    
    rst_n = 0;
    RWM_enable = 0;
    rw = 0;
    clear = 0;
    pause = 0;
    data_in = 0;
    
    #20 rst_n = 1;
    
    $display("=== Testing Write Operation (first 30 bytes) ===");
    #10;
    RWM_enable = 1;
    rw = 1;
    
    for (i = 0; i < 30; i = i + 1) begin
        data_in = test_data[i];
        @(posedge clk);
    end
    
    RWM_enable = 0;
    #20;
    
    $display("=== Testing Read Operation (verifying first 30 bytes) ===");
    RWM_enable = 1;
    rw = 0;
    i = 0;
    
    @(posedge clk);
    @(posedge clk);
    
    while (i < 30) begin
        @(posedge clk);
        if (RWM_valid) begin
            if (data_out == test_data[i]) begin
                $display("PASS: Address %d, Expected: %h, Got: %h", i, test_data[i], data_out);
            end else begin
                $display("FAIL: Address %d, Expected: %h, Got: %h", i, test_data[i], data_out);
            end
            i = i + 1;
        end
    end
    
    RWM_enable = 0;
    #20;
    
    $display("\n=== Test Complete ===");
    #10 $finish;
end

initial begin
    #10000;
    $display("ERROR: Test timeout!");
    $finish;
end

endmodule