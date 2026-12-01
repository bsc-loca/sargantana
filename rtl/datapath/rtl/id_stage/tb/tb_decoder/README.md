# Decoder RAS regression

From the core repository root, with cocotb 2.x and Verilator on `PATH`:

```sh
git submodule update --init rtl/datapath/rtl/exe_stage/rtl/fpu
make -C rtl/datapath/rtl/id_stage/tb/tb_decoder -f cocotb.mk
```

The test drives the real decoder and RAS, with instruction-queue backpressure
and IF/ID clearing modeled as inputs. It checks that stalled calls and returns
update the RAS, and that holding a correctly predicted jump does not repeat it.
