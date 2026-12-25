"""
A device may have no name, then the API returns "name": null for it,
also where the device is nested in another object.
"""
from importlib import import_module
from pathlib import Path

import pytest
import yaml

from .test_views import VERSIONS

FIXTURES = Path(__file__).parent.parent / "integration" / "fixtures"

# as NetBox returns it nested in an interface of an unnamed device
DEVICE = {"id": 98, "url": "/devices/98/", "display": "d (98)", "name": None}
ENTITY = {"id": 1, "url": "/e/1/", "display": "e", "name": "e"}
CABLE = {"id": 1, "url": "/cables/1/", "display": "#1", "label": ""}


def recorded_item(version: str, case: str) -> dict:
    """The first object of a response recorded for the integration tests."""
    with (FIXTURES / version / case / "cassette.yaml").open() as f:
        body = yaml.safe_load(f)["interactions"][0]["response"]["body"]
    return yaml.safe_load(body["string"])["results"][0]


def load(version: str, model: str, data: dict):
    client_module = import_module(f"annetbox.{version}.client_sync")
    client = getattr(client_module, f"Netbox{version.upper()}")("http://x")
    models = import_module(f"annetbox.{version}.models")
    factory = client._init_response_body_factory()  # noqa: SLF001
    return factory.load(data, getattr(models, model))


@pytest.mark.parametrize("version", VERSIONS)
@pytest.mark.parametrize(("model", "case"), [
    ("Interface", "dcim_all_interfaces_01"),
    ("ConsolePort", "dcim_console_ports_01"),
])
def test_component_of_unnamed_device(version, model, case):
    data = {**recorded_item(version, case), "device": DEVICE}
    assert load(version, model, data).device.name is None


@pytest.mark.parametrize("version", VERSIONS)
@pytest.mark.parametrize(("model", "data"), [
    ("LinkPeer", {**ENTITY, "cable": CABLE, "device": DEVICE}),
    ("InterfaceConnectedEndpoint", {**ENTITY, "device": DEVICE}),
    ("IpAddrAssignedObject", {**ENTITY, "device": DEVICE}),
    ("TraceTermination", {**ENTITY, "description": "", "device": DEVICE}),
])
def test_reference_to_unnamed_device(version, model, data):
    if model == "LinkPeer" and version == "v37":
        data = {**data, "cable": 1}  # 3.7 sends the id of the cable
    assert load(version, model, data).device.name is None


@pytest.mark.parametrize("version", VERSIONS)
def test_unnamed_neighbour_has_no_fqdn(version):
    views = import_module(f"annetbox.{version}.views")
    interface = load(version, "Interface", {
        **recorded_item(version, "dcim_all_interfaces_01"),
        "connected_endpoints": [
            {**ENTITY, "device": DEVICE},
            {**ENTITY, "device": {**DEVICE, "id": 2, "name": "sw"}},
        ],
    })
    device = load(version, "Device", recorded_item(
        version, "dcim_all_devices_01",
    ))
    converted = views.convert_device(device)
    converted.interfaces = views.convert_interfaces([interface])
    assert converted.neighbours_ids == [98, 2]
    assert converted.neighbours_fqdns == ["sw"]
