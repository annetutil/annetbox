from annetbox.base.client_async import BaseNetboxClient
from .client import NetboxV42Methods


class NetboxV42(NetboxV42Methods, BaseNetboxClient):
    pass
