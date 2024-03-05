import psutil

def list_usb_drives():
    usb_drives = []

    for partition in psutil.disk_partitions():
        print("partition: ",partition)
        print("partition opts: ", partition.opts)
        print("=======================================")
        if 'removable' in partition.opts or 'usb' in partition.opts:
            usb_drives.append(partition.device)
        if partition.mountpoint.startswith('/media'):
            usb_drives.append(partition.mountpoint)

    return usb_drives

list_of_drives = list_usb_drives()
print(psutil.disk_partitions())

print(len(list_of_drives))
print(list_of_drives)

