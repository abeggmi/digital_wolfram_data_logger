# Jetson configuration
The autorun files in [dw_start_files](/dw_start_files/) configure among other things the starting of the webserver on powering on the hardware.
In addition to the autorun files, some configuration of the [Jetson Nano](https://www.nvidia.com/de-de/autonomous-machines/embedded-systems/jetson-nano/product-development/) is required.
- Packages
    - Package management uses [apt-offline](https://wiki.ubuntuusers.de/apt/apt-offline/) and an external storage device update packages to the desired state.
        - Install apt-offline on the offline-system either via apt install apt-offline or if the system is already offline, copy the .deb files to ```/var/cache/apt/archive``` and run
            ```
            sudo dpkg -i python3-pycurl_7.44.1-4build1_arm64.deb
            sudo dpkg -i python3-pysimplesoap_1.16.2-3_all.deb
            sudo dpkg -i python3-magic_2%3a0.4.24-2_all.deb
            sudo dpkg -i python3-debianbts_3.2.0_all.deb
            sudo dpkg -i debian-archive-keyring_2021.1.1ubuntu2_all.deb
            sudo dpkg -i apt-offline_1.8.4-1_all.deb
            ```
        - to update packages, follow these steps:
            - create a signature file on the offline-system
            
                ```apt-offline set /tmp/signature.sig --update --upgrade```
            - copy the signature file to the online machine
            - download the packages, bundling them into an archive directory

                ```sudo apt-offline get <path>/signature.sig <path>/packages```
            - copy the directory to the offline machine
            - install the packages on the offline machine

                ```sudo apt-offline install <path>/packages/```

- Network configuraiton
    ...
- Access point?
- Automounting Flash drives
    - Automounting of system partitions is required so that a USB drive can be plugged into a port to copy out the measruement files of past runs.
    - The configuration of automounting is part of the system rules for removable media and drivers, the relevant file is <code>/etc/udev/rules.d/99-nv-ufs-mount.rules</code>
    - Set its content to:
    ```
    # SPDX-FileCopyrightText: Copyright (c) 2019 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
    # SPDX-License-Identifier: LicenseRef-NvidiaProprietary
    #
    # NVIDIA CORPORATION, its affiliates and licensors retain all intellectual
    # property and proprietary rights in and to this material, related
    # documentation and any modifications thereto. Any use, reproduction,
    # disclosure or distribution of this material and related documentation
    # without an express license agreement from NVIDIA CORPORATION or
    # its affiliates is strictly prohibited.

    # Mount UFS card when detected.
    ACTION=="add", KERNEL=="sd[a-z][0-9]", SUBSYSTEM=="block", RUN{program}+="/usr/bin/systemd-mount --no-block --automount=yes --collect $devnode /media/%E{ID_FS_UUID}"

    # Unmount UFS card when removed.
    ACTION=="remove", KERNEL=="sd[a-z][0-9]", SUBSYSTEM=="block", RUN{program}+="/usr/bin/systemd-umount /media/%E{ID_FS_UUID}"
    ```
    - Reload the rules with <code>sudo udevadm control --reload-rules</code>

# Starting the webserver