import datetime
import ipaddress
import re
from threading import Thread
import ping3
import psutil
from telnetlib3.sync import TelnetConnection


def obtain_ip():

    global ip

    addresses = psutil.net_if_addrs()

    for interface_keys in addresses.keys():

        if re.findall(r'N[a-zA-Z][0-9]*', interface_keys):
            nic = addresses[interface_keys]

            ip = nic[1]

            print(ip.address)

            return ip.address

def check_which_cmts(nsi_address):

    if re.findall(r'10.50.1.*', nsi_address):

        cmts_ip_address = '10.50.1.3'

        print(f"CMTS IP: {cmts_ip_address}")

        return cmts_ip_address

    elif re.findall(r'10.54.1.*', nsi_address):

        cmts_ip_address = '10.54.1.3'

        print(f"CMTS IP: {cmts_ip_address}")

        return cmts_ip_address

    else:

        input("Unable to locate ip address, please reconfigure NSI NIC and try again\nPress any key to exit")

        exit()


def check_if_cmts_is_up(cmts_ip):

    if ipaddress.ip_address(cmts_ip):

        try:

            print(ping3.ping(cmts_ip))

            return True

        except Exception:

            input(f"Unable to ping CMTS: {cmts_ip}\nCheck the NSI NIC and try again\nPress any key to exit")
    else:

        print("Incompatible format for an IP")

def wait_for_new_min():

       while True:

                current_time = datetime.datetime.now().strftime("%m%d%H%M%Y")

                current_time_seconds = datetime.datetime.now().strftime("%S")

                current_time_mseconds = datetime.datetime.now().strftime("%f")

                print(f"Waiting Until New Minute For Proper Sync {datetime.datetime.now()}")

                if current_time_seconds == "00":

                    current_time = datetime.datetime.now().strftime("%m%d%H%M%Y")

                    print(f"NEW MINUTE TIME: {datetime.datetime.now()}")

                    print(current_time)

                    return current_time


def telnet_into_cmts(cmts_ip):

    c_time = wait_for_new_min()

    if cmts_ip == "10.50.1.3":
    
        try:

            telnet_connection = TelnetConnection(cmts_ip, 23)

            telnet_connection.connect()

            telnet_connection.read_until("CASA-C3200 login:")
            
            telnet_connection.write("root\r\n")
            
            telnet_connection.read_until("Password:")

            telnet_connection.write("casa\r\n")
            
            telnet_connection.read_until("CASA-C3200>")

            telnet_connection.write("en\r\n")
            
            telnet_connection.read_until("Password:")

            telnet_connection.write("casa\r\n")
            
            #must run config in order to set clock
            telnet_connection.write("config\r\n")

            telnet_connection.write(f"system clock {c_time}\r\n")
            
        except Exception:

            print("cannot access telnet")

    elif cmts_ip == "10.54.1.3":

        try:

            telnet_connection = TelnetConnection(cmts_ip, 23)

            telnet_connection.connect()

            telnet_connection.read_until("CASA-C100G login:")
            
            telnet_connection.write("root\r\n")
            
            telnet_connection.read_until("Password:")

            telnet_connection.write("casa\r\n")
            
            telnet_connection.read_until("CASA-C100G>")

            telnet_connection.write("en\r\n")
            
            telnet_connection.read_until("Password:")

            telnet_connection.write("casa\r\n")
            
            #must run config in order to set clock
            telnet_connection.write("config\r\n")
            
            telnet_connection.write(f"system clock {c_time}\r\n")
                        
        except Exception:
            print("cannot access telnet")
        
def main():

    admin_machine_ip = obtain_ip()

    cmts_ip_address = check_which_cmts(admin_machine_ip)

    is_cmts_up = check_if_cmts_is_up(cmts_ip_address)

    if is_cmts_up == True:
        telnet_into_cmts(cmts_ip_address)
        input("Script Complete, Press Any Key To Exit")
    else:
        input("Error Setting Clock Within CMTS, Please Try Again\nPress Any Key to Exit")

if __name__ == '__main__':
    main()




