// SPDX-License-Identifier: Apache-2.0 WITH SHL-2.1
module decoder_ras_top
    import drac_pkg::*;
    import riscv_pkg::*;
(
    input logic clk_i, rstn_i, stall_i, flush_i, valid_i, taken_i,
    input logic [31:0] inst_i,
    input addrPC_t pc_i, target_i,
    output logic redirect_o,
    output addrPC_t target_o
);
    if_id_stage_t fetched;
    jal_id_if_t redirect;
    logic first_decode;
    // Same live-vs-saved selector as the datapath's ID-to-IQ path.
    always_ff @(posedge clk_i or negedge rstn_i) begin
        if (!rstn_i) first_decode <= 1'b0;
        else         first_decode <= !stall_i;
    end
    always_comb begin
        fetched = '0;
        fetched.valid = valid_i;
        fetched.inst = instruction_t'(inst_i);
        fetched.pc_inst = pc_i;
        fetched.bpred.decision = taken_i ? PRED_TAKEN : PRED_NOT_TAKEN;
        fetched.bpred.pred_addr = target_i;
    end
    assign redirect_o = redirect.valid;
    assign target_o = redirect.jump_addr;

    decoder dut (
        .clk_i, .rstn_i, .stall_i, .flush_i,
        .first_decode_i(first_decode),
        .from_f2_i(fetched), .decode_i(fetched), .is_compressed_i(1'b0),
        .priv_lvl_i(2'b11), .v_mode_i(1'b0), .frm_i('0), .csr_fs_i('0),
        .csr_vs_i('0), .csr_m_cmo_i('0), .csr_s_cmo_i('0), .csr_h_cmo_i('0),
        .vset_rs2_i('0), .vset_rs1_i('0), .csr_hu_i(1'b0), .write_vset_i(1'b0),
        .commit_vset_i(1'b0), .recover_commit_exception_i(1'b0),
        .recover_last_misspredict_i(1'b0), .vset_index_misspredict_i('0),
        .vleff_update_i(1'b0), .vleff_vl_i('0), .debug_mode_en_i(1'b0),
        .vl_short_o(), .prev_vtype_o(), .decode_instr_o(),
        .jal_id_if_o(redirect), .full_vset_queue_o()
    );
endmodule
