from annetbox.base.client_async import BaseNetboxClient
from .client import NetboxV41Methods


class NetboxV41(NetboxV41Methods, BaseNetboxClient):
    pass
