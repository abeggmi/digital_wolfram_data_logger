# Jetson configuration
The autorun files in [dw_start_files](/dw_start_files/) configure among other things the starting of the webserver on powering on the hardware.
In addition to the autorun files, some configuration of the [Jetson Nano](https://www.nvidia.com/de-de/autonomous-machines/embedded-systems/jetson-nano/product-development/) is required.
- Network configuraiton
    ...
- Access point?
- Automounting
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