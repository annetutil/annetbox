from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any


@dataclass
class Entity:
    id: int
    name: str
    display: str
    url: str


@dataclass
class EntityWithSlug(Entity):
    slug: str


@dataclass
class Label:
    value: str
    label: str


@dataclass
class DeviceType:
    id: int
    manufacturer: EntityWithSlug
    model: str
    slug: str


@dataclass
class IpFamily:
    value: int
    label: str


@dataclass
class DeviceIp:
    id: int
    display: str
    address: str
    family: IpFamily  # after 4.0 family has new structure, int -> dict


@dataclass
class CircuitBrief:
    id: int
    url: str
    display: str
    cid: str


@dataclass
class InterfaceCable:
    id: int
    label: str
    display: str
    url: str


@dataclass
class DeviceBrief(Entity):
    name: str | None  # a device may have no name


@dataclass
class LinkPeer:
    id: int
    display: str
    url: str
    cable: InterfaceCable
    device: DeviceBrief | None = None
    term_side: str | None = None
    circuit: CircuitBrief | None = None


@dataclass
class InterfaceType:
    value: str
    label: str


@dataclass
class InterfaceConnectedEndpoint(Entity):
    device: DeviceBrief | None = None
    cable: InterfaceCable | None = None


@dataclass
class InterfaceMode:
    value: str
    label: str


@dataclass
class InterfaceVlan(Entity):
    vid: int


@dataclass
class VrfBrief(Entity):
    rd: str | None
    description: str

@dataclass
class Interface(Entity):
    cable: InterfaceCable | None
    cable_end: str | None  # was an empty string, now None
    device: DeviceBrief
    label: str
    link_peers: list[LinkPeer]
    link_peers_type: str | None
    enabled: bool
    type: InterfaceType
    description: str
    connected_endpoints: list[InterfaceConnectedEndpoint] | None
    mode: InterfaceMode | None
    untagged_vlan: InterfaceVlan | None
    tagged_vlans: list[InterfaceVlan] | None
    created: datetime
    last_updated: datetime
    vrf: VrfBrief | None
    mgmt_only: bool
    lag: Entity | None
    mtu: int | None
    tags: list[EntityWithSlug]
    speed: int | None
    custom_fields: dict[str, Any]
    count_ipaddresses: int
    count_fhrp_groups: int


@dataclass
class ConsolePort(Entity):
    cable: InterfaceCable | None
    device: DeviceBrief
    label: str
    type: InterfaceType
    description: str
    link_peers: list[LinkPeer] | None
    link_peers_type: str | None
    connected_endpoints: list[InterfaceConnectedEndpoint] | None
    created: datetime
    last_updated: datetime


@dataclass
class RegionBrief(EntityWithSlug):
    description: str

@dataclass
class Region(EntityWithSlug):
    description: str
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    parent: EntityWithSlug | None = None


@dataclass
class SiteGroupBrief(EntityWithSlug):
    description: str


@dataclass
class SiteGroup(EntityWithSlug):
    description: str
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    parent: EntityWithSlug | None = None


@dataclass
class LocationBrief(EntityWithSlug):
    description: str


@dataclass
class Location(EntityWithSlug):
    site: Entity
    status: Label
    description: str
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    parent: EntityWithSlug | None = None
    tenant: EntityWithSlug | None = None
    facility: str = ""


@dataclass
class TenantGroupBrief(EntityWithSlug):
    description: str


@dataclass
class TenantGroup(EntityWithSlug):
    description: str
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    parent: EntityWithSlug | None = None


@dataclass
class TenantBrief(EntityWithSlug):
    description: str


@dataclass
class Tenant(EntityWithSlug):
    description: str
    comments: str
    tags: list[EntityWithSlug]
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    group: TenantGroupBrief | None = None


@dataclass
class Site(Entity):
    slug: str
    status: Label
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    region: RegionBrief | None = None
    group: SiteGroupBrief | None = None
    tenant: TenantBrief | None = None

@dataclass
class Device(Entity):
    name: str | None  # a device may have no name
    url: str
    display: str  # renamed in 3.x from display_name
    device_type: DeviceType
    role: EntityWithSlug  # device_role is depricated after 4.0
    tenant: EntityWithSlug | None
    platform: EntityWithSlug | None
    serial: str
    asset_tag: str | None
    site: EntityWithSlug
    location: LocationBrief | None
    rack: Entity | None
    position: float | None
    face: Label | None
    status: Label
    primary_ip: DeviceIp | None
    primary_ip4: DeviceIp | None
    primary_ip6: DeviceIp | None
    tags: list[EntityWithSlug]
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    comments: None | str
    cluster: Entity | None
    config_context: dict[str, Any] | None
    config_template: dict[str, Any] | None


@dataclass
class IpAddrAssignedObject(Entity):
    device: DeviceBrief | None = None
    virtual_machine: Entity | None = None


@dataclass
class IpAddress:
    id: int
    assigned_object_id: int | None
    assigned_object: IpAddrAssignedObject | None
    display: str
    family: IpFamily
    address: str
    status: Label
    role: Label | None
    tags: list[EntityWithSlug]
    created: datetime
    last_updated: datetime
    tenant: EntityWithSlug | None
    vrf: VrfBrief | None


class CableType(str, Enum):
    AOC = "aoc"
    CAT3 = "cat3"
    CAT5 = "cat5"
    CAT5E = "cat5e"
    CAT6 = "cat6"
    CAT6A = "cat6a"
    CAT7 = "cat7"
    CAT7A = "cat7a"
    CAT8 = "cat8"
    COAXIAL = "coaxial"
    DAC_ACTIVE = "dac-active"
    DAC_PASSIVE = "dac-passive"
    MMF = "mmf"
    MMF_OM1 = "mmf-om1"
    MMF_OM2 = "mmf-om2"
    MMF_OM3 = "mmf-om3"
    MMF_OM4 = "mmf-om4"
    MMF_OM5 = "mmf-om5"
    MRJ21_TRUNK = "mrj21-trunk"
    POWER = "power"
    SMF = "smf"
    SMF_OS1 = "smf-os1"
    SMF_OS2 = "smf-os2"
    VALUE_23 = ""


@dataclass
class GenericObject:
    object_type: str
    object_id: int


@dataclass
class Cable:
    id: int
    url: str
    display: str
    created: None | datetime
    last_updated: None | datetime
    custom_fields: dict[str, Any]
    tags: list[EntityWithSlug]
    type: CableType | None = None
    a_terminations: None | list[GenericObject] = None
    b_terminations: None | list[GenericObject] = None
    status: None | Label = None
    tenant: Entity | None = None
    label: None | str = None
    color: None | str = None
    length: None | float = None
    length_unit: Label | None = None
    description: None | str = None
    comments: None | str = None


@dataclass
class NewCable:
    custom_fields: dict[str, Any] | None = None
    tags: list[EntityWithSlug] | None = None
    type: CableType | None = None
    a_terminations: None | list[GenericObject] = None
    b_terminations: None | list[GenericObject] = None
    status: None | Label = None
    tenant: Entity | None = None
    label: None | str = None
    color: None | str = None
    length: None | float = None
    length_unit: Label | None = None
    description: None | str = None
    comments: None | str = None


@dataclass
class ItemToDelete:
    id: int


@dataclass
class Prefix:
    id: int
    prefix: str
    scope_type: str | None
    scope: Entity | None  # site is depricated after 4.2
    vrf: VrfBrief | None
    tenant: Entity | None
    vlan: Entity | None
    role: Entity | None
    tags: list[EntityWithSlug]
    status: Label
    is_pool: bool
    custom_fields: dict[str, Any]
    created: datetime
    description: str
    last_updated: datetime


@dataclass
class Vlan:
    id: int
    name: str
    display: str
    url: str
    prefix_count: int
    status: Label
    tags: list[EntityWithSlug]
    custom_fields: dict[str, Any]
    vid: int
    created: datetime
    last_updated: datetime
    role: Entity | None = None
    comments: str | None = None
    site: Entity | None = None
    tenant: EntityWithSlug | None = None
    group: EntityWithSlug | None = None


@dataclass
class Vrf:
    id: int
    name: str
    display: str
    url: str
    enforce_unique: bool
    created: datetime
    last_updated: datetime
    tags: list[EntityWithSlug]
    custom_fields: dict[str, Any]
    import_targets: list[EntityWithSlug]
    export_targets: list[EntityWithSlug]
    tenant: EntityWithSlug | None = None
    description: str | None = None
    comments: str | None = None
    rd: str | None = None


@dataclass
class FHRPGroupBrief:
    id: int
    group_id: int
    display: str
    protocol: str
    description: str


@dataclass
class FHRPGroup(FHRPGroupBrief):
    name: str
    auth_type: str | None
    auth_key: str
    tags: list[EntityWithSlug]
    custom_fields: dict[str, Any]
    ip_addresses: list[DeviceIp]
    comments: str | None = None


@dataclass
class FHRPGroupAssignmentBrief:
    id: int
    display: str
    priority: int

    interface_type: str | None
    interface_id: int | None
    group: FHRPGroupBrief


@dataclass
class TraceCable:
    id: int
    url: str
    type: str | None
    status: str
    label: str
    color: str
    length: float | None
    length_unit: str | None
    description: str


@dataclass
class TraceTermination:
    # interface/<>/trace returns bunch of different objects
    # with some common fields and some not

    # all objects
    id: int
    url: str
    display: str
    description: str

    # all except provider-networks
    cable: InterfaceCable | None = None

    # interfaces, front-ports, rear-ports
    name: str | None = None
    device: DeviceBrief | None = None

    # circuit-terminations
    term_side: str | None = None
    circuit: CircuitBrief | None = None


@dataclass
class TraceTuple:
    # interface/<>/trace retuns this
    # as a 3-tuple [[...], Cable, [...]]

    a_terminations: list[TraceTermination]
    cable: TraceCable | list[None]          # sometimes its an empty list
    b_terminations: list[TraceTermination]


@dataclass
class CircuitTermination:
    # In v4.2 the termination_a/z structure became polymorphic:
    # termination_type + termination_id point to the actual object,
    # which is exposed as the readOnly "termination" field.
    id: int
    url: str
    display: str
    description: str
    termination_type: str | None = None
    termination_id: int | None = None
    termination: Entity | None = None
    port_speed: int | None = None
    upstream_speed: int | None = None
    xconnect_id: str | None = None


@dataclass
class CircuitGroupAssignmentBrief:
    id: int
    url: str
    display: str
    group: Entity
    priority: Label | None = None


@dataclass
class Circuit:
    id: int
    url: str
    display: str
    cid: str
    provider: EntityWithSlug
    type: EntityWithSlug
    status: Label
    description: str
    comments: str
    tags: list[EntityWithSlug]
    custom_fields: dict[str, Any]
    created: datetime
    last_updated: datetime
    provider_account: Entity | None = None
    tenant: EntityWithSlug | None = None
    install_date: str | None = None
    termination_date: str | None = None
    commit_rate: int | None = None
    distance: float | None = None
    distance_unit: Label | None = None
    termination_a: CircuitTermination | None = None
    termination_z: CircuitTermination | None = None
    assignments: list[CircuitGroupAssignmentBrief] | None = None
