module top_tb_fixed();

reg  clk, rst_n, l_start, r_start, l_clear, r_clear;
integer cycle_count;
integer valid_count;
integer file_handle;

top TOP(clk, rst_n, l_start, r_start, l_clear, r_clear);

initial
begin
 clk = 0;
 cycle_count = 0;
 valid_count = 0;
 
 $dumpfile("../vcd/interface_tb.vcd");
 $dumpvars(0, top_tb_fixed);
 
 // Open file to track valid signals
 file_handle = $fopen("valid_count.txt", "w");
 
 $display("========================================");
 $display("FPGA Video Stitching Simulation Started");
 $display("========================================");

 rst_n = 0;
 l_clear = 0;
 r_clear = 0;
 l_start = 0;
 r_start = 0;
 #2;
 
 $display("[%0t] Starting cameras", $time);
 rst_n = 1;
 l_start = 1;
 r_start = 1;
 #2;
 
 l_start = 0;
 r_start = 0;
 
 #10860050;
 
 $display("========================================");
 $display("Simulation Complete!");
 $display("Total cycles: %0d", cycle_count);
 $display("Valid data count: %0d", valid_count);
 $display("========================================");
 
 $fclose(file_handle);
 $finish;
end

// Clock generation
always
begin
 clk = ~clk;
 #1;
end

// Count valid data outputs
always @(posedge clk)
begin
 cycle_count = cycle_count + 1;
 
 // Count when display has valid data
 if (TOP.DISPLAY.data_valid == 1'b1)
 begin
   valid_count = valid_count + 1;
   // Only print every 1000th valid data to avoid flooding
   if (valid_count % 10000 == 0)
   begin
     $display("[%0t] Valid outputs: %0d, Current data: %h", 
              $time, valid_count, TOP.DISPLAY.data_out);
   end
 end
 
 // Progress reporting every 500000 cycles
 if (cycle_count % 500000 == 0)
 begin
   $display("[Progress] Cycle: %8d (%.1f%%), Valid outputs: %d", 
            cycle_count, (cycle_count / 5430025.0) * 100, valid_count);
 end
end

endmodule