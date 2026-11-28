# 基于 OpenCV 的相机标定

计算机视觉课程作业：使用棋盘格图片估计相机内参和镜头畸变，并输出角点检测图、标定参数和去畸变示例。

## 功能

- 生成可打印的棋盘格标定板（默认 10×7 个方格，对应 9×6 个内角点）
- 检测并亚像素优化棋盘格角点
- 使用 OpenCV `calibrateCamera` 估计相机内参矩阵和畸变系数
- 计算重投影误差，保存 JSON 和 NPZ 参数文件
- 输出角点可视化及一张去畸变示例图

## 环境与运行

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python generate_chessboard.py
```

将生成的 `chessboard.png` 打印出来。尽量使用哑光纸张，打印时选择 100% / 实际大小，不要“适合页面”。用相机拍摄至少 10 张照片，改变棋盘在画面中的位置、距离和倾斜角度，确保整块棋盘清晰可见。把照片放进 `data/` 文件夹。

默认棋盘为 10×7 个方格，故内角点为 9×6：

```bash
python camera_calibration.py --images data --cols 9 --rows 6 --square-size 25
```

`--square-size` 是方格边长，默认以自定义单位计；若打印后每格边长为 25 mm，则填 25，平移量单位也为 mm。若棋盘尺寸不同，请按“内角点”而非方格数填写 `--cols` 和 `--rows`。

## 输出

运行后 `results/` 包含：

- `calibration.json`：相机矩阵、畸变系数、有效图片列表和误差
- `calibration.npz`：便于 Python 加载的参数文件
- `corners_*.jpg`：角点检测结果
- `undistorted_example.jpg`：去畸变示例

## 原理简述

棋盘格上角点的三维坐标由方格边长确定；对每张照片检测对应二维像点。通过多视角观测，求解针孔相机模型的内参矩阵与径向、切向畸变参数，使三维角点投影与图像检测点之间的重投影误差尽量小。RMS 误差以像素计，越小通常表示拟合越好；数据质量和角点覆盖范围同样重要。

内参矩阵形式为 `[[fx, 0, cx], [0, fy, cy], [0, 0, 1]]`；OpenCV 通常按 `[k1, k2, p1, p2, k3]` 顺序返回畸变系数。

本项目是教学演示工具。正式测量时应控制打印尺寸误差、对焦和快门，并采集覆盖画面各区域的多角度图片。
