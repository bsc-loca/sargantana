# Return-address stack regression

From the repository root, with Verilator 5.040 or newer, a C++ toolchain,
GNU Make, and cocotb 2.x on your PATH:

```sh
git submodule update --init rtl/datapath/rtl/exe_stage/rtl/fpu
make -C rtl/datapath/rtl/if_stage_1/tb/tb_return_address_stack
```

Install cocotb in an active Python virtual environment with
`python -m pip install 'cocotb>=2,<3'`. The FPU submodule supplies only
`fpnew_pkg.sv`, a dependency of the core's type definitions.

The testbench compares `empty_o` and the top address (when valid) against a
16-entry reference stack. It covers empty pops and recovery (issue #165),
overflow and LIFO order, idle, simultaneous push/pop, asynchronous reset,
and a reproducible sequence of 1,000 mixed operations.
