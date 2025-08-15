`timescale 1ns/1ps

module RWM_BRAM_tb;

reg clk;
reg rst_n;
reg RWM_enable;
reg rw;
reg clear;
reg pause;
reg GS_valid;
reg [7:0] data_in;

wire [7:0] data_out_1, data_out_2;
wire RWM_valid_1, RWM_valid_2;
wire RWM_done_1, RWM_done_2;

RWM_1_BRAM #(.N(10), .M(10)) uut1 (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .pause(pause),
    .data_in(data_in),
    .data_out(data_out_1),
    .RWM_valid(RWM_valid_1),
    .RWM_done(RWM_done_1)
);

RWM_2_BRAM #(.N(10), .M(10)) uut2 (
    .clk(clk),
    .rst_n(rst_n),
    .RWM_enable(RWM_enable),
    .rw(rw),
    .clear(clear),
    .GS_valid(GS_valid),
    .data_in(data_in),
    .data_out(data_out_2),
    .RWM_valid(RWM_valid_2),
    .RWM_done(RWM_done_2)
);

initial begin
    clk = 0;
    forever #5 clk = ~clk;
end

initial begin
    $dumpfile("RWM_BRAM_tb.vcd");
    $dumpvars(0, RWM_BRAM_tb);
    
    rst_n = 0;
    RWM_enable = 0;
    rw = 0;
    clear = 0;
    pause = 0;
    GS_valid = 0;
    data_in = 0;
    
    #20 rst_n = 1;
    
    $display("\n=== Testing RWM_1_BRAM Write Operation ===");
    #10;
    RWM_enable = 1;
    rw = 1;
    
    repeat(300) begin
        data_in = $random % 256;
        #10;
    end
    
    wait(RWM_done_1);
    $display("Write complete for RWM_1_BRAM");
    
    #20;
    RWM_enable = 0;
    #20;
    
    $display("\n=== Testing RWM_1_BRAM Read Operation ===");
    RWM_enable = 1;
    rw = 0;
    
    wait(RWM_done_1);
    $display("Read complete for RWM_1_BRAM");
    
    #20;
    RWM_enable = 0;
    #20;
    
    $display("\n=== Testing RWM_2_BRAM Write with GS_valid ===");
    RWM_enable = 1;
    rw = 1;
    
    repeat(100) begin
        GS_valid = 1;
        data_in = $random % 256;
        #10;
        if ($random % 10 == 0) begin
            GS_valid = 0;
            #30;
        end
    end
    
    GS_valid = 1;
    wait(RWM_done_2);
    $display("Write complete for RWM_2_BRAM");
    
    #20;
    RWM_enable = 0;
    GS_valid = 0;
    #20;
    
    $display("\n=== Testing Clear Operation ===");
    RWM_enable = 1;
    clear = 1;
    #10;
    clear = 0;
    
    wait(RWM_done_1 && RWM_done_2);
    $display("Clear complete for both modules");
    
    #100;
    $display("\n=== Test Complete ===");
    $finish;
end

always @(posedge clk) begin
    if (RWM_valid_1)
        $display("RWM_1 Read Data: %h", data_out_1);
    if (RWM_valid_2)
        $display("RWM_2 Read Data: %h", data_out_2);
end

endmodule