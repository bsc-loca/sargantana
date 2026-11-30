SIM ?= verilator
TOPLEVEL_LANG = verilog
COCOTB_TOPLEVEL = return_address_stack
COCOTB_TEST_MODULES = test_ras

ROOT := $(abspath ../../../../../..)
VERILOG_SOURCES = $(ROOT)/rtl/datapath/rtl/exe_stage/rtl/fpu/src/fpnew_pkg.sv \
                  $(ROOT)/includes/riscv_pkg.sv \
                  $(ROOT)/includes/drac_pkg.sv \
                  $(abspath ../../rtl/return_address_stack.sv)
ifeq ($(SIM),verilator)
COMPILE_ARGS += -Wno-fatal
endif

include $(shell cocotb-config --makefiles)/Makefile.sim
