from annetbox.base.client_async import BaseNetboxClient
from .client import NetboxV37Methods


class NetboxV37(NetboxV37Methods, BaseNetboxClient):
    pass
