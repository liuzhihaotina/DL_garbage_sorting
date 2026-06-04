#!/usr/bin/env python3
"""在容器中打开宿主机摄像头的最小脚本。

用法示例：
  python3 tmp/scripts/open_host_camera.py
  python3 tmp/scripts/open_host_camera.py --device 0

说明：
- 容器需要能访问宿主机摄像头设备（通常是 /dev/video0）
- 如果有图形界面转发，会弹出预览窗口；否则只负责打开并持续读取摄像头流
"""

from __future__ import annotations

import argparse
import os
import sys
import time

try:
    import cv2
except ImportError:
    print("错误：未安装 opencv-python / cv2。请先在环境中安装依赖。", file=sys.stderr)
    sys.exit(1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="打开宿主机摄像头")
    parser.add_argument("--device", type=int, default=0, help="摄像头设备编号，默认 0")
    parser.add_argument("--width", type=int, default=640, help="设置采集宽度")
    parser.add_argument("--height", type=int, default=480, help="设置采集高度")
    parser.add_argument(
        "--backend",
        choices=["auto", "v4l2"],
        default="auto",
        help="OpenCV 摄像头后端，Linux 下通常 auto 就够用",
    )
    return parser.parse_args()


def open_camera(device: int, width: int, height: int, backend: str):
    if backend == "v4l2":
        cap = cv2.VideoCapture(device, cv2.CAP_V4L2)
    else:
        cap = cv2.VideoCapture(device)

    if not cap.isOpened():
        raise RuntimeError(
            f"无法打开摄像头设备 {device}。请确认容器已映射宿主机摄像头，例如 /dev/video0。"
        )

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    return cap


def main() -> int:
    args = parse_args()
    cap = None
    try:
        cap = open_camera(args.device, args.width, args.height, args.backend)
        print(f"摄像头 {args.device} 已打开，按 Ctrl+C 退出。")

        preview_enabled = bool(os.environ.get("DISPLAY"))
        window_name = "host camera"

        if preview_enabled:
            try:
                cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            except Exception:
                preview_enabled = False

        while True:
            ret, frame = cap.read()
            if not ret:
                raise RuntimeError("摄像头已打开，但读取帧失败。")

            if preview_enabled:
                cv2.imshow(window_name, frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    break
            else:
                time.sleep(0.01)

    except KeyboardInterrupt:
        print("已退出。")
        return 0
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    finally:
        if cap is not None:
            cap.release()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
