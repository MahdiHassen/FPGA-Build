module top_tb_metrics();

reg  clk, rst_n, l_start, r_start, l_clear, r_clear;

// Cycle counters
integer cycle_count;
integer total_cycles;

// Stage tracking
integer image_load_start, image_load_end;
integer grayscale_start, grayscale_end;
integer filter_start, filter_end;
integer dog_start, dog_end;
integer keypoint_start, keypoint_end;
integer descriptor_start, descriptor_end;
integer matcher_start, matcher_end;
integer stitcher_start, stitcher_end;

// First/last data tracking
reg image_started, grayscale_started, filter_started;
reg keypoint_started, descriptor_started, matcher_started, stitcher_started;
integer first_output_cycle, last_output_cycle;
integer output_count;

// File handle for metrics
integer metrics_file;

// Instantiate top module
top TOP(clk, rst_n, l_start, r_start, l_clear, r_clear);

initial
begin
 clk = 0;
 cycle_count = 0;
 output_count = 0;
 
 // Initialize tracking flags
 image_started = 0;
 grayscale_started = 0;
 filter_started = 0;
 keypoint_started = 0;
 descriptor_started = 0;
 matcher_started = 0;
 stitcher_started = 0;
 
 // Initialize cycle markers
 image_load_start = -1;
 image_load_end = -1;
 grayscale_start = -1;
 grayscale_end = -1;
 filter_start = -1;
 filter_end = -1;
 dog_start = -1;
 dog_end = -1;
 keypoint_start = -1;
 keypoint_end = -1;
 descriptor_start = -1;
 descriptor_end = -1;
 matcher_start = -1;
 matcher_end = -1;
 stitcher_start = -1;
 stitcher_end = -1;
 first_output_cycle = -1;
 last_output_cycle = -1;
 
 // Open metrics file
 metrics_file = $fopen("../res/pipeline_metrics.txt", "w");
 $fwrite(metrics_file, "FPGA Video Stitching Pipeline Metrics\n");
 $fwrite(metrics_file, "=====================================\n\n");
 
 $dumpfile("../vcd/interface_tb.vcd");
 $dumpvars(0, top_tb_metrics);
 
 $display("========================================");
 $display("FPGA Video Stitching - Metrics Collection");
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
 
 // Run simulation
 #10860050;
 
 // Calculate total cycles
 total_cycles = cycle_count;
 
 // Write final metrics
 write_final_metrics();
 
 $display("========================================");
 $display("Simulation Complete!");
 $display("Metrics saved to: pipeline_metrics.txt");
 $display("========================================");
 
 $fclose(metrics_file);
 $finish;
end

// Clock generation
always
begin
 clk = ~clk;
 #1;
end

// Cycle counter and stage tracking
always @(posedge clk)
begin
 cycle_count = cycle_count + 1;
 
 // Track image loading (camera output)
 if (TOP.l_data_valid && !image_started) begin
   image_load_start = cycle_count;
   image_started = 1;
   $display("[Metrics] Image loading started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Image loading started\n", cycle_count);
 end
 
 // Track grayscale conversion
 if (TOP.l_GS_valid && !grayscale_started) begin
   grayscale_start = cycle_count;
   grayscale_started = 1;
   $display("[Metrics] Grayscale conversion started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Grayscale conversion started\n", cycle_count);
 end
 
 // Track filter operations (check filter5x5 valid signals)
 if (TOP.l_filter_valid && !filter_started) begin
   filter_start = cycle_count;
   filter_started = 1;
   $display("[Metrics] Filtering started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Filtering started\n", cycle_count);
 end
 
 // Track keypoint detection
 if (TOP.l_keypoint_valid && !keypoint_started) begin
   keypoint_start = cycle_count;
   keypoint_started = 1;
   $display("[Metrics] Keypoint detection started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Keypoint detection started\n", cycle_count);
 end
 
 // Track descriptor generation
 if (TOP.l_descriptor_valid && !descriptor_started) begin
   descriptor_start = cycle_count;
   descriptor_started = 1;
   $display("[Metrics] Descriptor generation started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Descriptor generation started\n", cycle_count);
 end
 
 // Track matching
 if (TOP.matcher_valid && !matcher_started) begin
   matcher_start = cycle_count;
   matcher_started = 1;
   $display("[Metrics] Matching started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Matching started\n", cycle_count);
 end
 
 // Track stitcher output
 if (TOP.stitcher_valid) begin
   if (!stitcher_started) begin
     stitcher_start = cycle_count;
     first_output_cycle = cycle_count;
     stitcher_started = 1;
     $display("[Metrics] Stitcher output started at cycle %d", cycle_count);
     $fwrite(metrics_file, "[%0d] First output generated\n", cycle_count);
   end
   output_count = output_count + 1;
   last_output_cycle = cycle_count;
 end
 
 // Progress reporting every 500000 cycles
 if (cycle_count % 500000 == 0) begin
   $display("[Progress] Cycle: %8d (%.1f%%)", 
            cycle_count, (cycle_count / 5430025.0) * 100);
 end
end

// Task to write final metrics
task write_final_metrics;
 integer latency_first_to_first;
 integer total_latency;
 integer stage_cycles;
 real clock_freq;
 real time_ms;
begin
 
 // Assume 100MHz clock for timing calculations
 clock_freq = 100000000; // 100 MHz
 
 $fwrite(metrics_file, "\n=====================================\n");
 $fwrite(metrics_file, "PIPELINE PERFORMANCE METRICS\n");
 $fwrite(metrics_file, "=====================================\n\n");
 
 $fwrite(metrics_file, "Total Simulation Cycles: %d\n", total_cycles);
 $fwrite(metrics_file, "Clock Frequency (assumed): 100 MHz\n");
 $fwrite(metrics_file, "Total Simulation Time: %.2f ms\n\n", (total_cycles / clock_freq) * 1000);
 
 $fwrite(metrics_file, "STAGE TIMING ANALYSIS\n");
 $fwrite(metrics_file, "-------------------------------------\n");
 
 // Image Loading
 if (image_load_start > 0) begin
   $fwrite(metrics_file, "Image Loading:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", image_load_start);
   $fwrite(metrics_file, "  Time: %.3f ms\n", (image_load_start / clock_freq) * 1000);
 end
 
 // Grayscale
 if (grayscale_start > 0) begin
   stage_cycles = grayscale_start - image_load_start;
   $fwrite(metrics_file, "\nGrayscale Conversion:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", grayscale_start);
   $fwrite(metrics_file, "  Cycles from image load: %d\n", stage_cycles);
   $fwrite(metrics_file, "  Latency: %.3f ms\n", (stage_cycles / clock_freq) * 1000);
 end
 
 // Filtering
 if (filter_start > 0) begin
   stage_cycles = filter_start - grayscale_start;
   $fwrite(metrics_file, "\nGaussian Filtering:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", filter_start);
   $fwrite(metrics_file, "  Cycles from grayscale: %d\n", stage_cycles);
   $fwrite(metrics_file, "  Latency: %.3f ms\n", (stage_cycles / clock_freq) * 1000);
 end
 
 // Keypoints
 if (keypoint_start > 0) begin
   stage_cycles = keypoint_start - filter_start;
   $fwrite(metrics_file, "\nKeypoint Detection:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", keypoint_start);
   $fwrite(metrics_file, "  Cycles from filter: %d\n", stage_cycles);
   $fwrite(metrics_file, "  Latency: %.3f ms\n", (stage_cycles / clock_freq) * 1000);
 end
 
 // Descriptors
 if (descriptor_start > 0) begin
   stage_cycles = descriptor_start - keypoint_start;
   $fwrite(metrics_file, "\nDescriptor Generation:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", descriptor_start);
   $fwrite(metrics_file, "  Cycles from keypoint: %d\n", stage_cycles);
   $fwrite(metrics_file, "  Latency: %.3f ms\n", (stage_cycles / clock_freq) * 1000);
 end
 
 // Matching
 if (matcher_start > 0) begin
   stage_cycles = matcher_start - descriptor_start;
   $fwrite(metrics_file, "\nKeypoint Matching:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", matcher_start);
   $fwrite(metrics_file, "  Cycles from descriptor: %d\n", stage_cycles);
   $fwrite(metrics_file, "  Latency: %.3f ms\n", (stage_cycles / clock_freq) * 1000);
 end
 
 // Stitching
 if (stitcher_start > 0) begin
   stage_cycles = stitcher_start - matcher_start;
   $fwrite(metrics_file, "\nFrame Stitching:\n");
   $fwrite(metrics_file, "  Start Cycle: %d\n", stitcher_start);
   $fwrite(metrics_file, "  Cycles from matching: %d\n", stage_cycles);
   $fwrite(metrics_file, "  Latency: %.3f ms\n", (stage_cycles / clock_freq) * 1000);
 end
 
 // Overall metrics
 $fwrite(metrics_file, "\n=====================================\n");
 $fwrite(metrics_file, "OVERALL PIPELINE METRICS\n");
 $fwrite(metrics_file, "=====================================\n");
 
 if (first_output_cycle > 0 && image_load_start > 0) begin
   latency_first_to_first = first_output_cycle - image_load_start;
   $fwrite(metrics_file, "\nFirst Input to First Output Latency:\n");
   $fwrite(metrics_file, "  Cycles: %d\n", latency_first_to_first);
   $fwrite(metrics_file, "  Time: %.3f ms\n", (latency_first_to_first / clock_freq) * 1000);
 end
 
 if (last_output_cycle > 0 && image_load_start > 0) begin
   total_latency = last_output_cycle - image_load_start;
   $fwrite(metrics_file, "\nTotal End-to-End Latency:\n");
   $fwrite(metrics_file, "  Cycles: %d\n", total_latency);
   $fwrite(metrics_file, "  Time: %.3f ms\n", (total_latency / clock_freq) * 1000);
 end
 
 $fwrite(metrics_file, "\nOutput Statistics:\n");
 $fwrite(metrics_file, "  Total outputs generated: %d\n", output_count);
 $fwrite(metrics_file, "  Expected outputs: 1215000\n");
 $fwrite(metrics_file, "  Completion: %.1f%%\n", (output_count / 1215000.0) * 100);
 
 if (output_count > 0 && (last_output_cycle - first_output_cycle) > 0) begin
   $fwrite(metrics_file, "\nOutput Generation Rate:\n");
   $fwrite(metrics_file, "  Output cycles: %d\n", last_output_cycle - first_output_cycle);
   $fwrite(metrics_file, "  Rate: %.2f outputs/cycle\n", 
           output_count * 1.0 / (last_output_cycle - first_output_cycle + 1));
 end
 
 $fwrite(metrics_file, "\n=====================================\n");
 $fwrite(metrics_file, "Metrics collection complete\n");
end
endtask

endmodule