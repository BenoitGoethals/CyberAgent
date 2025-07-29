
from typing import List

from hardware_model import SystemInfo
from rabbit_server_service import RabbitServerService
from singleton import Singleton


class Facade(metaclass=Singleton):

    def __init__(self, ):
        self._rabbit_service = RabbitServerService()
        self._rabbit_service.setup_connection()

    def get_info_hardware(self)->dict[str, SystemInfo]:
        dict_items=dict()
        list_har:List[SystemInfo]= self._rabbit_service.get_hardware_info()
        if list_har:
            for item in list_har:
                dict_items[item.os_info.computer_name] = item
        return dict_items
