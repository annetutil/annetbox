from adaptix import NameStyle, Retort, name_mapping
from descanso import RestBuilder

from .models import Status
from .rest import NetboxErrorRaiser

rest = RestBuilder(
    response_body_loader=Retort(recipe=[
        name_mapping(name_style=NameStyle.LOWER_KEBAB),
    ]),
    error_raiser=NetboxErrorRaiser(),
)


class NetboxStatusMethods:
    @rest.get("status")
    def status(self) -> Status:
        raise NotImplementedError
