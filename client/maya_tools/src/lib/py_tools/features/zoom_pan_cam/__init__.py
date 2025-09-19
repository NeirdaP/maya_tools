from maya_tools.src.lib.py_tools.features.zoom_pan_cam._camera_handler import (
    CameraHandler)


def run_zoom_pan_cam():
    cam_handler = CameraHandler()
    cam_handler.run()
    return cam_handler
