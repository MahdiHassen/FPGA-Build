module top_tb_debug();

reg  clk, rst_n, l_start, r_start, l_clear, r_clear;
integer cycle_count;
integer last_print_cycle;
real sim_time;

top TOP(clk, rst_n, l_start, r_start, l_clear, r_clear);

initial
begin
 clk = 0;
 cycle_count = 0;
 last_print_cycle = 0;
 
 $dumpfile("../vcd/interface_tb.vcd");
 $dumpvars(0, top_tb_debug);
 
 // Print initial debug info
 $display("========================================");
 $display("FPGA Video Stitching Simulation Started");
 $display("Time: %0t", $time);
 $display("========================================");

 rst_n = 0;
 l_clear = 0;
 r_clear = 0;
 l_start = 0;
 r_start = 0;
 #2;
 
 $display("[%0t] Reset released, starting cameras", $time);
 rst_n = 1;
 l_start = 1;
 r_start = 1;
 #2;
 
 $display("[%0t] Camera start signals deasserted", $time);
 l_start = 0;
 r_start = 0;
 
 // Total simulation time
 #10860050;
 
 $display("========================================");
 $display("Simulation Complete!");
 $display("Total cycles: %0d", cycle_count);
 $display("Time: %0t", $time);
 $display("========================================");
 $finish;
end

// Clock generation
always
begin
 clk = ~clk;
 #1;
end

// Cycle counter and progress reporting
always @(posedge clk)
begin
 cycle_count = cycle_count + 1;
 
 // Print progress every 100000 cycles (adjust as needed)
 if (cycle_count % 100000 == 0)
 begin
   sim_time = $realtime;
   $display("[Progress] Cycle: %8d | Time: %0t | Progress: %.1f%%", 
            cycle_count, $time, (cycle_count / 5430025.0) * 100);
   
   // Optional: Add more detailed state info
   // You can add signals from the design to monitor
   // For example:
   // $display("  Camera state: left=%d, right=%d", 
   //          TOP.LEFT_CAMERA.state, TOP.RIGHT_CAMERA.state);
 end
 
 // Major milestone reporting
 case(cycle_count)
   100000: $display("\n[MILESTONE] Image loading phase");
   500000: $display("\n[MILESTONE] Grayscale conversion phase");
   1000000: $display("\n[MILESTONE] Gaussian filtering phase");
   2000000: $display("\n[MILESTONE] DoG computation phase");
   3000000: $display("\n[MILESTONE] Keypoint detection phase");
   4000000: $display("\n[MILESTONE] Descriptor generation phase");
   5000000: $display("\n[MILESTONE] Matching and stitching phase");
 endcase
end

// Monitor key signals
initial
begin
 // Wait for simulation to stabilize
 #10;
 
 // Monitor display module output
 $monitor("[%0t] Display output: valid=%b, data=%h", 
          $time, TOP.DISPLAY.data_valid, TOP.DISPLAY.data_out);
end

endmodule