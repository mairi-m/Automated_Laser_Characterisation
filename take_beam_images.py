import pylablib as pll
from pylablib.devices import Thorlabs as tl
import matplotlib.pyplot as plt
import numpy as np
import time


##########################
# Variables
##########################
exposure = 1E-5 # seconds
stage_name = "DDSM100"

# Camera set-up
cam_serials = tl.list_cameras_tlcam()

if len(cam_serials) > 1:
    print("Error: Multiple cameras detected")
    exit()
else:
    print("Camera serial: ",cam_serials)
    cam = tl.ThorlabsTLCamera(cam_serials[0])
    print("Camera info: ", cam.get_sensor_info())


# Stage set-up
devices = tl.list_kinesis_devices()

if len(devices) > 1:
    print("Error: Multiple stages detected")
    exit()
else:
    print("Stage serial: ",devices[0][0])
    stage = tl.KinesisMotor(devices[0][0], scale=stage_name) # Tell it what stage it is for the unit calibration
    print("Stage status: ",stage.get_status())
    print("Home params 1: ", stage.get_homing_parameters())


    # Scale investigation
    #print("Scale: ", stage.get_scale())
    #print("Scale units: ", stage.get_scale_units())

    #steps_per_unit = stage.get_scale()[0]                            # Steps per metre
    #travel_meters = 0.1                                              # length of stage
    #print("Calculated max steps:", travel_meters * steps_per_unit)   # Number of steps possible


# Set device variables
cam.set_exposure(exposure) # seconds


# stage_range = np.linspace(0,200000,3)  # For using steps. The maximum number of steps is 200,000 (i think)
stage_range = np.arange(0, 0.11, 0.01) # In metres
stage_range_str = str(stage_range)
stage.setup_homing(velocity=0.025) # Speed up homing a bit.


# Home the stage and set the position reference to 0. Sometimes it gets confused where home is. This fixed by switching on and off again.
stage.home(sync=True, force=True) # Sync waits unitl homing is done, force makes it do it even when it thinks it is homed (sometimes it is wrong and is not homed)
if stage.is_homed():
    stage.set_position_reference(0)
    print("Homed position: ",stage.get_position())
else:
    print("Error: not homed")
    exit()

images = []

for x in stage_range:
    stage.move_to(x)
    stage.wait_move()
    print(stage.get_position())
    image = cam.snap()
    images.append(image)
    time.sleep(1)


cam.close()
stage.close()

for i,im in enumerate(images):
    np.save("Data/Lens_125mm/lens_125mm_pos{0}.npy".format(stage_range[i]), im, allow_pickle=True)

for i in range(len(images)):
    plt.figure(figsize=(8,6))
    plt.imshow(images[i], cmap="gray")
    cbar = plt.colorbar(shrink=0.6)
    cbar.set_label("Pixel Value")
    plt.title("Position {0} Exposure {1}".format(stage_range[i], exposure))
    plt.xlabel("Width (Pixels)")
    plt.ylabel("Height (Pixels)")
    plt.axvline(720, color="r", linestyle="--")
    plt.axhline(540, color="r", linestyle="--")
    plt.savefig("Images/Alignment/Lens_125mm/im_pos_{0}.png".format(stage_range[i]))

plt.show()