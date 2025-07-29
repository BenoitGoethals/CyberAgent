from agent.hardware_model import SystemInfo
from server_collerctor.facade import Facade
from server_collerctor.rabbit_server_service import RabbitServerService


def start_server():
   facade= Facade()
   while True:
       list_hard:{str,SystemInfo}=facade.get_info_hardware()
       for key,value in list_hard.items():
           print(f"Computer name: {key}")
           print(f"OS: {value.os_info.name} {value.os_info.version}")
           print(f"CPU: {value.cpu_info.total_cores} cores")


if __name__ == '__main__':
    start_server()