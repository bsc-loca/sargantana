# SPDX-License-Identifier: Apache-2.0 WITH SHL-2.1
from collections import deque
from random import Random

import cocotb
from cocotb.triggers import Timer


DEPTH = 16


class StackCheck:
    def __init__(self, dut):
        self.dut = dut
        self.expected = deque(maxlen=DEPTH)
        self.cycle = 0

    def check(self, context):
        empty = not self.expected
        assert int(self.dut.empty_o.value) == empty, f"{context}: expected empty_o={int(empty)}"
        if not empty:
            actual = int(self.dut.return_address_o.value)
            assert actual == self.expected[-1], (
                f"{context}: expected top {self.expected[-1]:#x}, got {actual:#x}"
            )

    async def reset(self):
        dut = self.dut
        dut.clk_i.value = 0
        dut.rstn_i.value = 1
        dut.push_i.value = 0
        dut.pop_i.value = 0
        dut.pc_execution_i.value = 0
        await Timer(5, unit="ns")
        dut.rstn_i.value = 0
        self.expected.clear()
        await Timer(5, unit="ns")
        self.check("asynchronous reset with clock stopped")
        dut.rstn_i.value = 1

    async def step(self, *, push=None, pop=False, context=""):
        dut = self.dut
        self.cycle += 1
        label = f"cycle {self.cycle} (push={push}, pop={pop}): {context}"
        dut.clk_i.value = 0
        dut.push_i.value = int(push is not None)
        dut.pop_i.value = int(pop)
        dut.pc_execution_i.value = 0 if push is None else push
        await Timer(5, unit="ns")
        self.check(f"{label}, before edge")
        if pop and push is not None:
            if self.expected:
                self.expected[-1] = push
        elif pop:
            if self.expected:
                self.expected.pop()
        elif push is not None:
            self.expected.append(push)
        dut.clk_i.value = 1
        await Timer(5, unit="ns")
        self.check(f"{label}, after edge")


@cocotb.test()
async def empty_pop_recovery(dut):
    ras = StackCheck(dut)
    await ras.reset()
    for _ in range(33):
        await ras.step(pop=True, context="unmatched return")
    for i in range(32):
        await ras.step(push=0x1000 + 4 * i, context="call after underflow")
        await ras.step(pop=True, context="matched return")


@cocotb.test()
async def seventeenth_nested_return(dut):
    ras = StackCheck(dut)
    await ras.reset()
    for i in range(DEPTH + 1):
        await ras.step(push=0x2000 + 4 * i)
    for _ in range(DEPTH):
        await ras.step(pop=True)
    await ras.step(pop=True, context="return whose address was overwritten")
    await ras.step(push=0x3000)
    await ras.step(pop=True)


@cocotb.test()
async def idle_replace_and_reset(dut):
    ras = StackCheck(dut)
    await ras.reset()
    await ras.step(push=0x100, pop=True, context="replace on empty creates no entry")
    for i in range(DEPTH):
        await ras.step(push=0x4000 + 4 * i)
    await ras.step()
    await ras.step(push=0x5000, pop=True, context="replace top at capacity")
    for _ in range(DEPTH):
        await ras.step(pop=True)
    await ras.step(push=0x6000)
    await ras.reset()
    await ras.step(push=0)
    await ras.step(pop=True)


@cocotb.test()
async def mixed_operations(dut):
    ras = StackCheck(dut)
    await ras.reset()
    rng = Random(165)
    width = len(dut.pc_execution_i)
    for _ in range(1000):
        op = rng.randrange(4)
        await ras.step(push=rng.getrandbits(width) if op & 1 else None, pop=bool(op & 2))
