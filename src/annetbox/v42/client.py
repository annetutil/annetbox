from collections.abc import Iterable
from datetime import datetime

import dateutil.parser
from adaptix import Retort, loader, name_mapping
from descanso import RestBuilder

from annetbox.base.collect import collect
from annetbox.base.models import PagingResponse
from annetbox.base.rest import CableIdsDumper, NetboxErrorRaiser
from .models import (
    Cable,
    Circuit,
    ConsolePort,
    Device,
    Entity,
    FHRPGroup,
    FHRPGroupAssignmentBrief,
    Interface,
    IpAddress,
    Location,
    NewCable,
    Prefix,
    Region,
    Site,
    SiteGroup,
    Tenant,
    TenantGroup,
    TraceTuple,
    Vlan,
    Vrf,
)

rest = RestBuilder(
    request_body_dumper=Retort(recipe=[
        name_mapping(NewCable, omit_default=True),
    ]),
    response_body_loader=Retort(recipe=[
        loader(datetime, dateutil.parser.parse),
        name_mapping(TraceTuple, as_list=True),
    ]),
    query_param_dumper=Retort(),
    error_raiser=NetboxErrorRaiser(),
)


class NetboxV42Methods:
    # dcim
    @rest.get("dcim/interfaces/")
    def dcim_interfaces(
        self,
        id: list[int] | None = None,
        cable_id: list[int] | None = None,
        cable_id__n: list[int] | None = None,
        device: list[str] | None = None,
        device__n: list[str] | None = None,
        device_id: list[int] | None = None,
        device_id__n: list[int] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Interface]:
        raise NotImplementedError

    dcim_all_interfaces = collect(
        dcim_interfaces, field="device_id", batch_size=10,  # heavy request
    )
    dcim_all_interfaces_by_id = collect(dcim_interfaces, field="id")

    @rest.get("dcim/interfaces/{id}/")
    def dcim_interface(self, id: int) -> Interface:
        raise NotImplementedError

    @rest.get("dcim/interfaces/{id}/trace/")
    def dcim_interface_trace(self, id: int) -> list[TraceTuple]:
        raise NotImplementedError

    @rest.get("dcim/console-ports/")
    def dcim_console_ports(
        self,
        id: list[int] | None = None,
        device: list[str] | None = None,
        device__n: list[str] | None = None,
        device_id: list[int] | None = None,
        device_id__n: list[int] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[ConsolePort]:
        raise NotImplementedError

    dcim_all_console_ports = collect(dcim_console_ports, field="device_id")
    dcim_all_console_ports_by_id = collect(dcim_console_ports, field="id")

    @rest.get("dcim/console-ports/{id}/")
    def dcim_console_port(self, id: int) -> ConsolePort:
        raise NotImplementedError

    @rest.get("dcim/cables/")
    def dcim_cables(
        self,
        device: list[str] | None = None,
        device_id: list[int] | None = None,
        interface_id: list[int] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Cable]:
        raise NotImplementedError

    dcim_all_cables = collect(dcim_cables, field="interface_id")

    @rest.post("dcim/cables/")
    def dcim_cable_create(self, body: NewCable) -> Cable:
        raise NotImplementedError

    @rest.post("dcim/cables/")
    def dcim_cable_bulk_create(
        self,
        body: list[NewCable],
    ) -> list[Cable]:
        raise NotImplementedError

    @rest.delete("dcim/cables/", request_body_dumper=CableIdsDumper())
    def dcim_cable_bulk_delete(self, body: Iterable[int]) -> None:
        raise NotImplementedError

    @rest.delete("dcim/cables/{id}/")
    def dcim_cable_delete(self, id: int) -> None:
        raise NotImplementedError

    @rest.get("dcim/devices/")
    def dcim_devices(
        self,
        name: list[str] | None = None,
        name__empty: bool | None = None,
        name__ic: list[str] | None = None,
        name__ie: list[str] | None = None,
        name__iew: list[str] | None = None,
        name__isw: list[str] | None = None,
        name__n: list[str] | None = None,
        name__nic: list[str] | None = None,
        name__nie: list[str] | None = None,
        name__niew: list[str] | None = None,
        name__nisw: list[str] | None = None,
        id: list[int] | None = None,
        tag: list[str] | None = None,
        site: list[str] | None = None,
        role: list[str] | None = None,
        device_type: list[str] | None = None,
        tenant: list[str] | None = None,
        status: list[str] | None = None,
        asset_tag: list[str] | None = None,
        platform: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Device]:
        raise NotImplementedError

    dcim_all_devices = collect(dcim_devices)
    dcim_all_devices_by_id = collect(dcim_devices, field="id")

    @rest.get("dcim/devices/?brief=1")
    def dcim_devices_brief(
        self,
        name: list[str] | None = None,
        name__empty: bool | None = None,
        name__ic: list[str] | None = None,
        name__ie: list[str] | None = None,
        name__iew: list[str] | None = None,
        name__isw: list[str] | None = None,
        name__n: list[str] | None = None,
        name__nic: list[str] | None = None,
        name__nie: list[str] | None = None,
        name__niew: list[str] | None = None,
        name__nisw: list[str] | None = None,
        id: list[int] | None = None,
        tag: list[str] | None = None,
        site: list[str] | None = None,
        role: list[str] | None = None,
        device_type: list[str] | None = None,
        tenant: list[str] | None = None,
        status: list[str] | None = None,
        asset_tag: list[str] | None = None,
        platform: list[str] | None = None,
        has_oob_ip: bool | None = None,
        has_primary_ip: bool | None = None,
        location_id: list[int] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Entity]:
        raise NotImplementedError

    dcim_all_devices_brief = collect(dcim_devices_brief)
    dcim_all_devices_brief_by_id = collect(dcim_devices_brief, field="id")

    @rest.get("dcim/devices/{device_id}/")
    def dcim_device(
        self,
        device_id: int,
    ) -> Device:
        raise NotImplementedError

    @rest.get("dcim/sites/")
    def dcim_sites(
        self,
        name: list[str] | None = None,
        slug: list[str] | None = None,
        id: list[int] | None = None,
        region: list[str] | None = None,
        group: list[str] | None = None,
        tenant: list[str] | None = None,
        status: list[str] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Site]:
        raise NotImplementedError

    dcim_all_sites = collect(dcim_sites)
    dcim_all_sites_by_id = collect(dcim_sites, field="id")

    @rest.get("dcim/sites/{site_id}/")
    def dcim_site(self, site_id: int) -> Site:
        raise NotImplementedError

    @rest.get("dcim/regions/")
    def dcim_regions(
        self,
        id: list[int] | None = None,
        name: list[str] | None = None,
        slug: list[str] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Region]:
        raise NotImplementedError

    dcim_all_regions = collect(dcim_regions)
    dcim_all_regions_by_id = collect(dcim_regions, field="id")

    @rest.get("dcim/regions/{region_id}/")
    def dcim_region(self, region_id: int) -> Region:
        raise NotImplementedError

    @rest.get("dcim/site-groups/")
    def dcim_site_groups(
        self,
        id: list[int] | None = None,
        name: list[str] | None = None,
        slug: list[str] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[SiteGroup]:
        raise NotImplementedError

    dcim_all_site_groups = collect(dcim_site_groups)
    dcim_all_site_groups_by_id = collect(dcim_site_groups, field="id")

    @rest.get("dcim/site-groups/{site_group_id}/")
    def dcim_site_group(self, site_group_id: int) -> SiteGroup:
        raise NotImplementedError

    @rest.get("dcim/locations/")
    def dcim_locations(
        self,
        id: list[int] | None = None,
        name: list[str] | None = None,
        slug: list[str] | None = None,
        site: list[str] | None = None,
        site_id: list[int] | None = None,
        parent: list[str] | None = None,
        parent_id: list[int] | None = None,
        status: list[str] | None = None,
        tenant: list[str] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Location]:
        raise NotImplementedError

    dcim_all_locations = collect(dcim_locations)
    dcim_all_locations_by_id = collect(dcim_locations, field="id")

    @rest.get("dcim/locations/{location_id}/")
    def dcim_location(self, location_id: int) -> Location:
        raise NotImplementedError

    @rest.get("tenancy/tenant-groups/")
    def tenancy_tenant_groups(
        self,
        id: list[int] | None = None,
        name: list[str] | None = None,
        slug: list[str] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[TenantGroup]:
        raise NotImplementedError

    tenancy_all_tenant_groups = collect(tenancy_tenant_groups)
    tenancy_all_tenant_groups_by_id = collect(
        tenancy_tenant_groups, field="id",
    )

    @rest.get("tenancy/tenant-groups/{tenant_group_id}/")
    def tenancy_tenant_group(self, tenant_group_id: int) -> TenantGroup:
        raise NotImplementedError

    @rest.get("tenancy/tenants/")
    def tenancy_tenants(
        self,
        id: list[int] | None = None,
        name: list[str] | None = None,
        slug: list[str] | None = None,
        group: list[str] | None = None,
        group_id: list[int] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Tenant]:
        raise NotImplementedError

    tenancy_all_tenants = collect(tenancy_tenants)
    tenancy_all_tenants_by_id = collect(
        tenancy_tenants, field="id",
    )

    @rest.get("tenancy/tenants/{tenant_id}/")
    def tenancy_tenant(self, tenant_id: int) -> Tenant:
        raise NotImplementedError

    # ipam
    @rest.get("ipam/ip-addresses/")
    def ipam_ip_addresses(
        self,
        interface_id: list[int] | None = None,
        device_id: list[int] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[IpAddress]:
        raise NotImplementedError

    ipam_all_ip_addresses = collect(ipam_ip_addresses, field="interface_id")

    @rest.get("ipam/ip-addresses/{id}/")
    def ipam_ip_address(
        self,
        id: int,
    ) -> IpAddress:
        raise NotImplementedError

    @rest.get("ipam/prefixes/")
    def prefixes(
        self,
        prefix: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Prefix]:
        raise NotImplementedError

    ipam_all_prefixes = collect(prefixes, field="prefix")

    @rest.get("ipam/vlans/")
    def ipam_vlans(
        self,
        id: list[int] | None = None,
        vid: list[int] | None = None,
        group: list[str] | None = None,
        status: list[str] | None = None,
        tag: list[str] | None = None,
        tenant: list[str] | None = None,
        name: list[str] | None = None,
        name__ic: list[str] | None = None,
        role: list[str] | None = None,
        site: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Vlan]:
        raise NotImplementedError

    ipam_all_vlans = collect(ipam_vlans, field="vid")
    ipam_all_vlans_by_id = collect(ipam_vlans, field="id")

    @rest.get("ipam/vrfs/")
    def ipam_vrfs(
        self,
        id: list[int] | None = None,
        tag: list[str] | None = None,
        tenant: list[str] | None = None,
        name: list[str] | None = None,
        name__ic: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Vrf]:
        raise NotImplementedError

    ipam_all_vrfs = collect(ipam_vrfs, field="vid")
    ipam_all_vrfs_by_id = collect(ipam_vrfs, field="id")

    @rest.get("ipam/fhrp-groups/")
    def ipam_fhrp_groups(
        self,
        id: list[int] | None = None,
        tag: list[str] | None = None,
        protocol: list[str] | None = None,
        name: list[str] | None = None,
        name__ic: list[str] | None = None,
        related_ip: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[FHRPGroup]:
        raise NotImplementedError

    ipam_all_fhrp_groups = collect(ipam_fhrp_groups)
    ipam_all_fhrp_groups_by_id = collect(ipam_fhrp_groups, field="id")

    @rest.get("ipam/fhrp-group-assignments/?brief=1")
    def ipam_fhrp_group_assignments_brief(
        self,
        id: list[int] | None = None,
        interface_id: list[int] | None = None,
        device: list[str] | None = None,
        device_id: list[int] | None = None,
        group_id: list[int] | None = None,

        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[FHRPGroupAssignmentBrief]:
        raise NotImplementedError

    ipam_all_fhrp_group_assignments = collect(
        ipam_fhrp_group_assignments_brief,
    )
    ipam_all_fhrp_group_assignments_by_interface = collect(
        ipam_fhrp_group_assignments_brief, field="interface_id",
    )

    # circuits
    @rest.get("circuits/circuits/")
    def circuits(
        self,
        id: list[int] | None = None,
        cid: list[str] | None = None,
        cid__ic: list[str] | None = None,
        status: list[str] | None = None,
        provider: list[str] | None = None,
        provider_id: list[int] | None = None,
        type: list[str] | None = None,
        type_id: list[int] | None = None,
        tenant: list[str] | None = None,
        site: list[str] | None = None,
        site_id: list[int] | None = None,
        region: list[str] | None = None,
        tag: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PagingResponse[Circuit]:
        raise NotImplementedError

    circuits_all = collect(circuits)
    circuits_all_by_id = collect(circuits, field="id")

    @rest.get("circuits/circuits/{id}/")
    def circuit(self, id: int) -> Circuit:
        raise NotImplementedError
