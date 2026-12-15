# Author: Mairi MacIain
# Date October 2026
# 
# This is a combination of camera_help.py and grab_single_frame.py. It has issues with 
# 'data_dimensions': (1080, 1440)

import numpy as np
import argparse
import os
import time
import cv2
import matplotlib.pyplot as plt
from thorlabs_tsi_sdk.tl_camera import TLCameraSDK, OPERATION_MODE

parser = argparse.ArgumentParser()
parser.add_argument(
    "--exp",
    type=int,
    default=1,
    help="Camera exposure in microseconds (default: %(default)s)",
)
parser.add_argument(
    "--pos",
    type=str,
    help="either back or for",
)
exposure = parser.parse_args().exp
pos = parser.parse_args().pos

dll_path = r"C:\Program Files\Thorlabs\Scientific Imaging\ThorCam"
os.add_dll_directory(dll_path)
os.environ["PATH"] = dll_path + os.pathsep + os.environ["PATH"]


with TLCameraSDK() as sdk:
    available_cameras = sdk.discover_available_cameras()

    if len(available_cameras) < 1:
        print("No cameras detected")
        exit()
    elif len(available_cameras) >1:
        print("Multiple cameras detected")
        exit()
    else:
        print("Available Camera: ", available_cameras)


    with sdk.open_camera(available_cameras[0]) as camera:
        camera.operation_mode = OPERATION_MODE.SOFTWARE_TRIGGERED
        camera.exposure_time_us = exposure  # set exposure to 11 ms
        camera.frames_per_trigger_zero_for_unlimited = 0  # start camera in continuous mode
        camera.image_poll_timeout_ms = 1000  # 1 second polling timeout

        t_arm = time.time()
        camera.arm(3)
        #print(f"arm() took {time.time() - t_arm:.2f} s")

        camera.issue_software_trigger()
        frame = camera.get_pending_frame_or_null()



        if frame is None:
            camera.disarm()
            print("Unable to acquire image, program exiting...")
            exit()

        #plt.hist(frame.image_buffer)
        #plt.show

        print("frame #{} received!".format(frame.frame_count))
        image = np.copy(frame.image_buffer).reshape(camera.image_height_pixels, camera.image_width_pixels) 

        print(np.max(image))




        camera.disarm()


        plt.figure(figsize=(12,10))
        plt.imshow(image, cmap="gray")
        cbar = plt.colorbar(shrink=0.6)
        cbar.set_label("Pixel Value")
        plt.xlabel("Width (Pixels)")
        plt.ylabel("Height (Pixels)")
        plt.axvline(camera.image_width_pixels/2, color="r", linestyle="--")
        plt.axhline(camera.image_height_pixels/2, color="r", linestyle="--")
        plt.title("Image (Exposure {0}ms)".format(exposure*1e-3))

        plt.savefig("Images/Alignment/{0}.png".format(pos))

        #plt.figure(figsize=(8,6))
        #plt.imshow(image[550:650, 650:750], cmap="gray")
        #cbar = plt.colorbar(shrink=0.6)
        #cbar.set_label("Pixel Value")
        #plt.xlabel("Width (Pixels)")
        #plt.ylabel("Height (Pixels)")
        #plt.title("Centre Image (Exposure {0}ms)".format(exposure*1e-3))

        #plt.figure(figsize=(8,6))
        #plt.xlabel("Pixel Value")
        #plt.ylabel("Counts")
        #plt.title("Histogram")
        #plt.hist(image.ravel(), bins=2**8, log=True)
        #plt.savefig("Images/Alignment/hist_mag_iris_mirror_exp_{0}.png".format(exposure*1e-3))
        #plt.show()



    print("Done")