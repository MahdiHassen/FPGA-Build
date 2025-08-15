module RWM_2_BRAM(
input           clk,
input           rst_n,
input           RWM_enable,
input           rw,
input           clear,
input           GS_valid,
input [7:0]     data_in,
output reg [7:0] data_out,
output          RWM_valid,
output reg      RWM_done
);

parameter N = 450, M = 450;
localparam ADDR_WIDTH = 18;
localparam DATA_DEPTH = N*M;

reg [7:0] bram_mem [0:DATA_DEPTH-1];

reg [ADDR_WIDTH-1:0] addr;
reg [ADDR_WIDTH-1:0] addr_next;
reg [ADDR_WIDTH-1:0] clear_addr;

reg [2:0] CS, NS;
parameter INACTIVE = 3'b000, READ = 3'b001, WRITE = 3'b010, WAIT = 3'b011, CLEANUP = 3'b100;

reg write_en;
reg [7:0] write_data;

always @(posedge clk) begin
    if (write_en)
        bram_mem[addr] <= write_data;
    data_out <= bram_mem[addr_next];
end

always @(posedge clk or negedge rst_n) begin
    if (~rst_n) begin
        CS <= INACTIVE;
        addr <= 0;
        clear_addr <= 0;
    end
    else begin
        CS <= NS;
        
        case (NS)
            INACTIVE: begin
                addr <= 0;
            end
            
            WRITE: begin
                if (CS == WRITE && GS_valid) begin
                    addr <= (addr == DATA_DEPTH-1) ? 0 : addr + 1;
                end
            end
            
            READ: begin
                if (CS == READ) begin
                    addr <= (addr == DATA_DEPTH-1) ? 0 : addr + 1;
                end
            end
            
            WAIT: begin
            end
            
            CLEANUP: begin
                clear_addr <= (clear_addr == DATA_DEPTH-1) ? 0 : clear_addr + 1;
            end
        endcase
    end
end

always @(*) begin
    NS = CS;
    RWM_done = 1'b0;
    write_en = 1'b0;
    write_data = 8'h00;
    addr_next = addr;
    
    case (CS)
        INACTIVE: begin
            if (RWM_enable) begin
                if (clear)
                    NS = CLEANUP;
                else if (!rw)
                    NS = READ;
                else
                    NS = GS_valid ? WRITE : WAIT;
            end
        end
        
        WRITE: begin
            if (GS_valid) begin
                write_en = 1'b1;
                write_data = data_in;
            end
            
            if (!GS_valid && addr != DATA_DEPTH-1) begin
                NS = WAIT;
            end
            else begin
                NS = (addr == DATA_DEPTH-1) ? INACTIVE : WRITE;
            end
            RWM_done = (addr == DATA_DEPTH-1) ? 1'b1 : 1'b0;
        end
        
        READ: begin
            addr_next = addr;
            
            NS = (addr == DATA_DEPTH-1) ? INACTIVE : READ;
            RWM_done = (addr == DATA_DEPTH-1) ? 1'b1 : 1'b0;
        end
        
        WAIT: begin
            if (GS_valid) begin
                NS = WRITE;
            end
        end
        
        CLEANUP: begin
            write_en = 1'b1;
            write_data = 8'h00;
            addr_next = clear_addr;
            
            if (clear_addr == DATA_DEPTH-1) begin
                NS = INACTIVE;
                RWM_done = 1'b1;
            end
        end
    endcase
end

assign RWM_valid = (CS == READ);

endmodule