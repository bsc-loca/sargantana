# SPDX-License-Identifier: Apache-2.0 WITH SHL-2.1
import cocotb
from cocotb.triggers import Timer


CALL = 0x008000EF  # jal ra, +8
RET = 0x00008067   # jalr zero, 0(ra)


async def cycle(dut, inst=None, pc=0, *, stall=False, predicted=None, flush=False):
    dut.clk_i.value = 0
    dut.valid_i.value = inst is not None
    dut.inst_i.value = inst or 0
    dut.pc_i.value = pc
    dut.stall_i.value = stall
    dut.flush_i.value = flush
    dut.taken_i.value = predicted is not None
    dut.target_i.value = predicted or 0
    await Timer(5, unit="ns")
    redirect = int(dut.target_o.value) if dut.redirect_o.value else None
    dut.clk_i.value = 1
    await Timer(5, unit="ns")
    return redirect


async def reset(dut):
    dut.rstn_i.value = 0
    await cycle(dut)
    dut.rstn_i.value = 1
    await cycle(dut)


@cocotb.test()
async def stalled_call_still_predicts_return(dut):
    await reset(dut)
    await cycle(dut, CALL, 0x100)
    assert await cycle(dut, CALL, 0x200, stall=True) == 0x208
    # The redirect clears IF/ID even though the queue is full.
    await cycle(dut, stall=True)
    await cycle(dut)
    assert await cycle(dut, RET) == 0x204, "stalled call lost its return address"
    assert await cycle(dut, RET) == 0x104


@cocotb.test()
async def stalled_return_consumes_top(dut):
    await reset(dut)
    await cycle(dut, CALL, 0x100)
    await cycle(dut, CALL, 0x200)
    assert await cycle(dut, RET, stall=True) == 0x204
    await cycle(dut, stall=True)
    await cycle(dut)
    assert await cycle(dut, RET) == 0x104, "stalled return did not consume the top"


@cocotb.test()
async def held_correctly_predicted_jumps_update_once(dut):
    await reset(dut)
    await cycle(dut, CALL, 0x100)
    for stalled in (True, True, False):
        assert await cycle(dut, CALL, 0x200, stall=stalled, predicted=0x208) is None
    for stalled in (True, True, False):
        assert await cycle(dut, RET, stall=stalled, predicted=0x204) is None
    assert await cycle(dut, RET) == 0x104
    assert await cycle(dut, RET) is None
