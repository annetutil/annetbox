from annetbox.base.client_sync import BaseNetboxClient
from .client import NetboxV41Methods


class NetboxV41(NetboxV41Methods, BaseNetboxClient):
    pass
