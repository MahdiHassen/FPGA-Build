module top_tb_metrics_fixed();

reg  clk, rst_n, l_start, r_start, l_clear, r_clear;

// Cycle counters
integer cycle_count;
integer total_cycles;

// Stage tracking - both start AND end times
integer image_load_start, image_load_end;
integer grayscale_start, grayscale_end;
integer filter_start, filter_end;
integer dog_start, dog_end;
integer keypoint_start, keypoint_end;
integer descriptor_start, descriptor_end;
integer matcher_start, matcher_end;
integer stitcher_start, stitcher_end;

// Stage duration counters
integer image_load_duration;
integer grayscale_duration;
integer filter_duration;
integer keypoint_duration;
integer descriptor_duration;
integer matcher_duration;
integer stitcher_duration;

// Active counters for each stage
integer image_active_cycles;
integer grayscale_active_cycles;
integer filter_active_cycles;
integer keypoint_active_cycles;
integer descriptor_active_cycles;
integer matcher_active_cycles;
integer stitcher_active_cycles;

// Flags to track if stages are active
reg image_active, grayscale_active, filter_active;
reg keypoint_active, descriptor_active, matcher_active, stitcher_active;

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
 
 // Initialize active flags
 image_active = 0;
 grayscale_active = 0;
 filter_active = 0;
 keypoint_active = 0;
 descriptor_active = 0;
 matcher_active = 0;
 stitcher_active = 0;
 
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
 
 // Initialize duration counters
 image_active_cycles = 0;
 grayscale_active_cycles = 0;
 filter_active_cycles = 0;
 keypoint_active_cycles = 0;
 descriptor_active_cycles = 0;
 matcher_active_cycles = 0;
 stitcher_active_cycles = 0;
 
 // Open metrics file
 metrics_file = $fopen("../res/pipeline_metrics_detailed.txt", "w");
 $fwrite(metrics_file, "FPGA Video Stitching Pipeline Metrics (Detailed)\n");
 $fwrite(metrics_file, "================================================\n\n");
 
 $dumpfile("../vcd/metrics_detailed.vcd");
 $dumpvars(0, top_tb_metrics_fixed);
 
 $display("========================================");
 $display("FPGA Video Stitching - Detailed Metrics");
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
 $display("Metrics saved to: pipeline_metrics_detailed.txt");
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

// Cycle counter and detailed stage tracking
always @(posedge clk)
begin
 cycle_count = cycle_count + 1;
 
 // ===== IMAGE LOADING TRACKING =====
 // Track when camera starts outputting valid data
 if (TOP.l_data_valid && !image_started) begin
   image_load_start = cycle_count;
   image_started = 1;
   image_active = 1;
   $display("[Metrics] Image loading started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Image loading started\n", cycle_count);
 end
 
 // Count active cycles for image loading
 if (TOP.l_data_valid) begin
   image_active_cycles = image_active_cycles + 1;
 end
 
 // Detect when image loading completes (when valid signal stops)
 if (!TOP.l_data_valid && image_active && image_load_end == -1 && image_active_cycles > 1000) begin
   image_load_end = cycle_count;
   image_active = 0;
   $display("[Metrics] Image loading completed at cycle %d (duration: %d cycles)", 
            cycle_count, image_load_end - image_load_start);
   $fwrite(metrics_file, "[%0d] Image loading completed (duration: %d cycles)\n", 
           cycle_count, image_load_end - image_load_start);
 end
 
 // ===== GRAYSCALE CONVERSION TRACKING =====
 if (TOP.l_GS_valid && !grayscale_started) begin
   grayscale_start = cycle_count;
   grayscale_started = 1;
   grayscale_active = 1;
   $display("[Metrics] Grayscale conversion started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Grayscale conversion started\n", cycle_count);
 end
 
 if (TOP.l_GS_valid) begin
   grayscale_active_cycles = grayscale_active_cycles + 1;
 end
 
 if (TOP.l_GS_done && grayscale_active && grayscale_end == -1) begin
   grayscale_end = cycle_count;
   grayscale_active = 0;
   $display("[Metrics] Grayscale completed at cycle %d (duration: %d cycles)", 
            cycle_count, grayscale_end - grayscale_start);
   $fwrite(metrics_file, "[%0d] Grayscale completed (duration: %d cycles)\n", 
           cycle_count, grayscale_end - grayscale_start);
 end
 
 // ===== FILTER OPERATIONS TRACKING =====
 if (TOP.l_filter_valid && !filter_started) begin
   filter_start = cycle_count;
   filter_started = 1;
   filter_active = 1;
   $display("[Metrics] Filtering started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Filtering started\n", cycle_count);
 end
 
 if (TOP.l_filter_valid) begin
   filter_active_cycles = filter_active_cycles + 1;
 end
 
 // Estimate filter completion when valid stops after processing enough data
 if (!TOP.l_filter_valid && filter_active && filter_end == -1 && filter_active_cycles > 100000) begin
   filter_end = cycle_count;
   filter_active = 0;
   $display("[Metrics] Filtering completed at cycle %d (duration: %d cycles)", 
            cycle_count, filter_end - filter_start);
   $fwrite(metrics_file, "[%0d] Filtering completed (duration: %d cycles)\n", 
           cycle_count, filter_end - filter_start);
 end
 
 // ===== KEYPOINT DETECTION TRACKING =====
 if (TOP.l_keypoint_valid && !keypoint_started) begin
   keypoint_start = cycle_count;
   keypoint_started = 1;
   keypoint_active = 1;
   $display("[Metrics] Keypoint detection started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Keypoint detection started\n", cycle_count);
 end
 
 if (TOP.l_keypoint_valid) begin
   keypoint_active_cycles = keypoint_active_cycles + 1;
 end
 
 if (TOP.l_keypoint_done && keypoint_active && keypoint_end == -1) begin
   keypoint_end = cycle_count;
   keypoint_active = 0;
   $display("[Metrics] Keypoint detection completed at cycle %d (duration: %d cycles)", 
            cycle_count, keypoint_end - keypoint_start);
   $fwrite(metrics_file, "[%0d] Keypoint detection completed (duration: %d cycles)\n", 
           cycle_count, keypoint_end - keypoint_start);
 end
 
 // ===== DESCRIPTOR GENERATION TRACKING =====
 if (TOP.l_descriptor_valid && !descriptor_started) begin
   descriptor_start = cycle_count;
   descriptor_started = 1;
   descriptor_active = 1;
   $display("[Metrics] Descriptor generation started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Descriptor generation started\n", cycle_count);
 end
 
 if (TOP.l_descriptor_valid) begin
   descriptor_active_cycles = descriptor_active_cycles + 1;
 end
 
 if (TOP.l_descriptor_done && descriptor_active && descriptor_end == -1) begin
   descriptor_end = cycle_count;
   descriptor_active = 0;
   $display("[Metrics] Descriptor generation completed at cycle %d (duration: %d cycles)", 
            cycle_count, descriptor_end - descriptor_start);
   $fwrite(metrics_file, "[%0d] Descriptor generation completed (duration: %d cycles)\n", 
           cycle_count, descriptor_end - descriptor_start);
 end
 
 // ===== MATCHING TRACKING =====
 if (TOP.matcher_valid && !matcher_started) begin
   matcher_start = cycle_count;
   matcher_started = 1;
   matcher_active = 1;
   $display("[Metrics] Matching started at cycle %d", cycle_count);
   $fwrite(metrics_file, "[%0d] Matching started\n", cycle_count);
 end
 
 if (TOP.matcher_valid) begin
   matcher_active_cycles = matcher_active_cycles + 1;
 end
 
 // Estimate matcher completion when valid stops after processing
 if (!TOP.matcher_valid && matcher_active && matcher_end == -1 && matcher_active_cycles > 100) begin
   matcher_end = cycle_count;
   matcher_active = 0;
   $display("[Metrics] Matching completed at cycle %d (duration: %d cycles)", 
            cycle_count, matcher_end - matcher_start);
   $fwrite(metrics_file, "[%0d] Matching completed (duration: %d cycles)\n", 
           cycle_count, matcher_end - matcher_start);
 end
 
 // ===== STITCHER OUTPUT TRACKING =====
 if (TOP.stitcher_valid) begin
   if (!stitcher_started) begin
     stitcher_start = cycle_count;
     first_output_cycle = cycle_count;
     stitcher_started = 1;
     stitcher_active = 1;
     $display("[Metrics] Stitcher output started at cycle %d", cycle_count);
     $fwrite(metrics_file, "[%0d] First output generated\n", cycle_count);
   end
   output_count = output_count + 1;
   last_output_cycle = cycle_count;
   stitcher_active_cycles = stitcher_active_cycles + 1;
 end
 
 // Detect when stitching completes (when we reach expected output count)
 if (output_count >= 1215000 && stitcher_active && stitcher_end == -1) begin
   stitcher_end = cycle_count;
   stitcher_active = 0;
   $display("[Metrics] Stitching completed at cycle %d (duration: %d cycles)", 
            cycle_count, stitcher_end - stitcher_start);
   $fwrite(metrics_file, "[%0d] Stitching completed (duration: %d cycles)\n", 
           cycle_count, stitcher_end - stitcher_start);
 end
 
 // Progress reporting every 500000 cycles
 if (cycle_count % 500000 == 0) begin
   $display("[Progress] Cycle: %8d (%.1f%%) | Active stages: %s%s%s%s%s%s%s", 
            cycle_count, (cycle_count / 5430025.0) * 100,
            image_active ? "IMG " : "",
            grayscale_active ? "GS " : "",
            filter_active ? "FLT " : "",
            keypoint_active ? "KP " : "",
            descriptor_active ? "DSC " : "",
            matcher_active ? "MTH " : "",
            stitcher_active ? "STH " : "");
 end
end

// Task to write final metrics
task write_final_metrics;
 integer latency_first_to_first;
 integer total_latency;
 real clock_freq;
 real throughput;
begin
 
 // Assume 100MHz clock for timing calculations
 clock_freq = 100000000; // 100 MHz
 
 $fwrite(metrics_file, "\n================================================\n");
 $fwrite(metrics_file, "DETAILED PIPELINE PERFORMANCE METRICS\n");
 $fwrite(metrics_file, "================================================\n\n");
 
 $fwrite(metrics_file, "Total Simulation Cycles: %d\n", total_cycles);
 $fwrite(metrics_file, "Clock Frequency (assumed): 100 MHz\n");
 $fwrite(metrics_file, "Total Simulation Time: %.2f ms\n\n", (total_cycles / clock_freq) * 1000);
 
 $fwrite(metrics_file, "================================================\n");
 $fwrite(metrics_file, "STAGE DURATION ANALYSIS (Actual Processing Time)\n");
 $fwrite(metrics_file, "================================================\n\n");
 
 // Image Loading
 if (image_load_start > 0 && image_load_end > 0) begin
   image_load_duration = image_load_end - image_load_start;
   $fwrite(metrics_file, "1. IMAGE LOADING:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", image_load_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", image_load_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", image_load_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", image_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (image_load_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (image_active_cycles * 100.0) / image_load_duration);
 end
 
 // Grayscale
 if (grayscale_start > 0 && grayscale_end > 0) begin
   grayscale_duration = grayscale_end - grayscale_start;
   $fwrite(metrics_file, "2. GRAYSCALE CONVERSION:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", grayscale_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", grayscale_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", grayscale_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", grayscale_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (grayscale_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (grayscale_active_cycles * 100.0) / grayscale_duration);
 end
 
 // Filtering
 if (filter_start > 0 && filter_end > 0) begin
   filter_duration = filter_end - filter_start;
   $fwrite(metrics_file, "3. GAUSSIAN FILTERING:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", filter_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", filter_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", filter_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", filter_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (filter_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (filter_active_cycles * 100.0) / filter_duration);
 end
 
 // Keypoints
 if (keypoint_start > 0 && keypoint_end > 0) begin
   keypoint_duration = keypoint_end - keypoint_start;
   $fwrite(metrics_file, "4. KEYPOINT DETECTION:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", keypoint_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", keypoint_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", keypoint_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", keypoint_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (keypoint_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (keypoint_active_cycles * 100.0) / keypoint_duration);
 end
 
 // Descriptors
 if (descriptor_start > 0 && descriptor_end > 0) begin
   descriptor_duration = descriptor_end - descriptor_start;
   $fwrite(metrics_file, "5. DESCRIPTOR GENERATION:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", descriptor_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", descriptor_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", descriptor_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", descriptor_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (descriptor_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (descriptor_active_cycles * 100.0) / descriptor_duration);
 end
 
 // Matching
 if (matcher_start > 0 && matcher_end > 0) begin
   matcher_duration = matcher_end - matcher_start;
   $fwrite(metrics_file, "6. KEYPOINT MATCHING:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", matcher_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", matcher_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", matcher_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", matcher_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (matcher_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (matcher_active_cycles * 100.0) / matcher_duration);
 end
 
 // Stitching
 if (stitcher_start > 0 && stitcher_end > 0) begin
   stitcher_duration = stitcher_end - stitcher_start;
   $fwrite(metrics_file, "7. FRAME STITCHING:\n");
   $fwrite(metrics_file, "   Start Cycle:        %d\n", stitcher_start);
   $fwrite(metrics_file, "   End Cycle:          %d\n", stitcher_end);
   $fwrite(metrics_file, "   Total Duration:     %d cycles\n", stitcher_duration);
   $fwrite(metrics_file, "   Active Cycles:      %d cycles\n", stitcher_active_cycles);
   $fwrite(metrics_file, "   Time:              %.3f ms\n", (stitcher_duration / clock_freq) * 1000);
   $fwrite(metrics_file, "   Efficiency:        %.1f%%\n\n", (stitcher_active_cycles * 100.0) / stitcher_duration);
 end
 
 // Pipeline overlap analysis
 $fwrite(metrics_file, "================================================\n");
 $fwrite(metrics_file, "PIPELINE OVERLAP ANALYSIS\n");
 $fwrite(metrics_file, "================================================\n\n");
 
 if (grayscale_start > 0 && image_load_end > 0) begin
   if (grayscale_start < image_load_end) begin
     $fwrite(metrics_file, "Image→Grayscale Overlap: %d cycles\n", image_load_end - grayscale_start);
   end else begin
     $fwrite(metrics_file, "Image→Grayscale Gap: %d cycles\n", grayscale_start - image_load_end);
   end
 end
 
 if (filter_start > 0 && grayscale_end > 0) begin
   if (filter_start < grayscale_end) begin
     $fwrite(metrics_file, "Grayscale→Filter Overlap: %d cycles\n", grayscale_end - filter_start);
   end else begin
     $fwrite(metrics_file, "Grayscale→Filter Gap: %d cycles\n", filter_start - grayscale_end);
   end
 end
 
 if (keypoint_start > 0 && filter_end > 0) begin
   if (keypoint_start < filter_end) begin
     $fwrite(metrics_file, "Filter→Keypoint Overlap: %d cycles\n", filter_end - keypoint_start);
   end else begin
     $fwrite(metrics_file, "Filter→Keypoint Gap: %d cycles\n", keypoint_start - filter_end);
   end
 end
 
 // Overall metrics
 $fwrite(metrics_file, "\n================================================\n");
 $fwrite(metrics_file, "OVERALL PIPELINE METRICS\n");
 $fwrite(metrics_file, "================================================\n\n");
 
 if (first_output_cycle > 0 && image_load_start > 0) begin
   latency_first_to_first = first_output_cycle - image_load_start;
   $fwrite(metrics_file, "First Input to First Output Latency:\n");
   $fwrite(metrics_file, "  Cycles: %d\n", latency_first_to_first);
   $fwrite(metrics_file, "  Time: %.3f ms\n\n", (latency_first_to_first / clock_freq) * 1000);
 end
 
 if (last_output_cycle > 0 && image_load_start > 0) begin
   total_latency = last_output_cycle - image_load_start;
   $fwrite(metrics_file, "Total End-to-End Latency:\n");
   $fwrite(metrics_file, "  Cycles: %d\n", total_latency);
   $fwrite(metrics_file, "  Time: %.3f ms\n\n", (total_latency / clock_freq) * 1000);
 end
 
 $fwrite(metrics_file, "Output Statistics:\n");
 $fwrite(metrics_file, "  Total outputs generated: %d\n", output_count);
 $fwrite(metrics_file, "  Expected outputs: 1215000 (450x900x3)\n");
 $fwrite(metrics_file, "  Completion: %.1f%%\n\n", (output_count / 1215000.0) * 100);
 
 if (output_count > 0 && stitcher_duration > 0) begin
   throughput = (output_count * clock_freq) / stitcher_duration;
   $fwrite(metrics_file, "Output Generation Performance:\n");
   $fwrite(metrics_file, "  Throughput: %.2f pixels/second\n", throughput);
   $fwrite(metrics_file, "  Rate: %.2f outputs/cycle\n", output_count * 1.0 / stitcher_duration);
 end
 
 // Calculate total active processing time
 $fwrite(metrics_file, "\n================================================\n");
 $fwrite(metrics_file, "PROCESSING EFFICIENCY SUMMARY\n");
 $fwrite(metrics_file, "================================================\n\n");
 
 $fwrite(metrics_file, "Total Active Processing Cycles:\n");
 $fwrite(metrics_file, "  Image Loading:    %8d cycles\n", image_active_cycles);
 $fwrite(metrics_file, "  Grayscale:        %8d cycles\n", grayscale_active_cycles);
 $fwrite(metrics_file, "  Filtering:        %8d cycles\n", filter_active_cycles);
 $fwrite(metrics_file, "  Keypoint Det:     %8d cycles\n", keypoint_active_cycles);
 $fwrite(metrics_file, "  Descriptor Gen:   %8d cycles\n", descriptor_active_cycles);
 $fwrite(metrics_file, "  Matching:         %8d cycles\n", matcher_active_cycles);
 $fwrite(metrics_file, "  Stitching:        %8d cycles\n", stitcher_active_cycles);
 $fwrite(metrics_file, "  ----------------------------------------\n");
 $fwrite(metrics_file, "  Total Active:     %8d cycles\n\n", 
         image_active_cycles + grayscale_active_cycles + filter_active_cycles +
         keypoint_active_cycles + descriptor_active_cycles + matcher_active_cycles +
         stitcher_active_cycles);
 
 $fwrite(metrics_file, "Overall Pipeline Efficiency: %.1f%%\n", 
         ((image_active_cycles + grayscale_active_cycles + filter_active_cycles +
           keypoint_active_cycles + descriptor_active_cycles + matcher_active_cycles +
           stitcher_active_cycles) * 100.0) / total_cycles);
 
 $fwrite(metrics_file, "\n================================================\n");
 $fwrite(metrics_file, "Metrics collection complete\n");
end
endtask

endmodule