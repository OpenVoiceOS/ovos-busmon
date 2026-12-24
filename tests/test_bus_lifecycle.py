"""The service starts while the bus is down, and connects again after a drop."""
from __future__ import annotations

import asyncio

import pytest

import ovos_busmon.service as service


class _AsyncBus:
    """The connection surface of AsyncMessageBusClient."""

    def __init__(self, up: bool):
        self.up = asyncio.Event()
        if up:
            self.up.set()
        self.connected = False
        self.connections = 0
        self.closed = False

    async def connect(self):
        # AsyncMessageBusClient.connect() retries until the bus answers
        await self.up.wait()
        self.connected = True
        self.connections += 1

    async def close(self):
        self.closed = True
        self.connected = False

    def on(self, event, callback): pass

    def remove(self, event, callback): pass


async def _until(condition):
    async def poll():
        while not condition():
            await asyncio.sleep(0.01)

    await asyncio.wait_for(poll(), 2)


@pytest.fixture
def use_bus(monkeypatch):
    def use(bus):
        monkeypatch.setattr(service, "_make_bus", lambda host, port: bus)
        monkeypatch.setattr(service, "RECONNECT_DELAY", 0.01, raising=False)
        return bus
    return use


async def test_the_service_starts_while_the_bus_is_down(use_bus):
    bus = use_bus(_AsyncBus(up=False))
    context = service.lifespan(service.app)
    await asyncio.wait_for(context.__aenter__(), 2)
    assert not service._bus_is_connected(service._capture_bus)

    bus.up.set()
    await _until(lambda: service._bus_is_connected(service._capture_bus))
    await context.__aexit__(None, None, None)
    assert bus.closed


async def test_the_service_stops_while_the_bus_is_down(use_bus):
    bus = use_bus(_AsyncBus(up=False))
    context = service.lifespan(service.app)
    await asyncio.wait_for(context.__aenter__(), 2)
    await asyncio.wait_for(context.__aexit__(None, None, None), 2)
    assert bus.closed


async def test_the_service_connects_again_after_a_drop(use_bus):
    bus = use_bus(_AsyncBus(up=True))
    async with service.lifespan(service.app):
        await _until(lambda: bus.connections == 1)
        bus.connected = False
        await _until(lambda: bus.connections == 2)
        assert service._bus_is_connected(service._capture_bus)
