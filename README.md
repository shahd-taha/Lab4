# Lab 4 - Face detection with ROS 2 image topics

Shahd Taha Awad Mohammed

Mariam Mohamed Beshr (9542)

Nour Tamer Mohamed Safeieldine (9286)

For this lab I made a ROS 2 package with two nodes. One publishes frames from a video (or the
webcam), the other finds faces in those frames with OpenCV and publishes the result.
I also made a custom message for the bounding boxes.

## What is in here

- `msg/BBox.msg` - one box: `x, y, w, h` (pixels). I also added a `geometry_msgs/Pose` for the bonus.
- `msg/BBoxArray.msg` - a header and a list of `BBox`, so several faces can be sent at once.
- `scripts/image_publisher_node.py` - publishes `/image_raw`.
- `scripts/detection_node.py` - subscribes to `/image_raw`, publishes `/image_with_detection` and `/raw_detection`.
- `launch/face_detection.launch.py` - starts both nodes.
- `resources/haarcascade_frontalface_default.xml` - the OpenCV face model (copied here so nothing extra needs installing).

| Topic | Type | What it is |
|---|---|---|
| `/image_raw` | `sensor_msgs/Image` | frames from the video/camera |
| `/image_with_detection` | `sensor_msgs/Image` | same frames with green boxes |
| `/raw_detection` | `lab4_face_detection/BBoxArray` | detected boxes |

## Build

Needs ROS 2 (I used Jazzy, Humble should work too) plus `python3-opencv` and `python3-numpy`.

```bash
git clone https://github.com/shahd-taha/Lab4.git
cd Lab4
colcon build
source install/setup.bash
```

## Run

With a video file:
### Important note &rarr; change user-name in the path 
```bash
ros2 launch lab4_face_detection face_detection.launch.py video_path:=//home/user-name/Lab4/docs/Video/face.mp4

```

With the webcam (just leave out video_path):
```bash
ros2 launch lab4_face_detection face_detection.launch.py
```

To see the result:
```bash
ros2 run rqt_image_view rqt_image_view     # pick /image_with_detection
ros2 topic echo /raw_detection
```

## Parameters

Publisher: `video_path`, `camera_index`, `fps`, `loop`.
Detector: `scale_factor`, `min_neighbors`, `min_size`, `real_face_width_m`, `focal_length_px`.

If it detects too many wrong things, raise `min_neighbors`. If it misses small faces, lower `min_size`.

## Bonus - pose

Each box also has a `pose`. The distance is estimated with `z = focal_length * real_face_width / box_width`
(assuming a face is about 16 cm wide), and x/y come from where the box centre is in the image.
The orientation is not estimated, it is always identity. The focal length (600 px) is a guess,
so the distances are only approximate unless you calibrate for your camera.

## Results

Screenshots of rqt_image_view are in the `docs/` folder.

## Limitations

Haar cascades only work well on faces that look straight at the camera, and they can give some
false detections in bad lighting.
