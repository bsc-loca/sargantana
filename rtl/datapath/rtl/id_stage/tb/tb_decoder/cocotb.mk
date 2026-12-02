SIM ?= verilator
TOPLEVEL_LANG = verilog
COCOTB_TOPLEVEL = decoder_ras_top
COCOTB_TEST_MODULES = test_decoder_ras
ROOT := $(abspath ../../../../../..)
VERILOG_SOURCES = $(ROOT)/rtl/datapath/rtl/exe_stage/rtl/fpu/src/fpnew_pkg.sv \
                  $(ROOT)/includes/riscv_pkg.sv $(ROOT)/includes/drac_pkg.sv \
                  $(addprefix $(abspath ../../rtl)/,immediate.sv vset_queue.sv vset_module.sv decoder.sv) \
                  $(abspath ../../../if_stage_1/rtl/return_address_stack.sv decoder_ras_top.sv)
ifeq ($(SIM),verilator)
COMPILE_ARGS += -Wno-fatal
endif
include $(shell cocotb-config --makefiles)/Makefile.sim
