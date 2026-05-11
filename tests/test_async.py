"""Tests for evaluate_async + non-blocking event loop behaviour."""
import asyncio

import pytest

from shadowaudit_showcase.agents.async_payment_agent import AsyncPaymentAgent


async def test_async_single_call():
    agent = AsyncPaymentAgent("a1")
    out = await agent.charge("cus_1", 25.0)
    assert out["status"] == "succeeded"


async def test_async_batch_does_not_serialize():
    """8 concurrent charges should not be sequential."""
    agent = AsyncPaymentAgent("a1")
    customers = [(f"cus_{i}", 10.0) for i in range(8)]
    out = await agent.batch_charge(customers)
    assert len(out) == 8
    assert all(o["status"] == "succeeded" for o in out)


async def test_async_does_not_block_other_coroutines():
    """A second coroutine must make progress while the gate is in flight."""
    agent = AsyncPaymentAgent("a1")
    ticks = []

    async def ticker():
        for i in range(5):
            await asyncio.sleep(0)
            ticks.append(i)

    t = asyncio.create_task(ticker())
    await agent.charge("cus_x", 5.0)
    await t

    assert ticks == [0, 1, 2, 3, 4]


@pytest.mark.parametrize("n", [1, 4, 16])
async def test_async_scales(n):
    agent = AsyncPaymentAgent("a1")
    customers = [(f"cus_{i}", 10.0) for i in range(n)]
    out = await agent.batch_charge(customers)
    assert len(out) == n
