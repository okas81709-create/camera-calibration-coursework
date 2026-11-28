"""Chessboard camera calibration and image undistortion using OpenCV."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def calibrate(image_dir: Path, cols: int, rows: int, square_size: float, output: Path) -> None:
    """Calibrate from images; cols/rows are inner-corner counts."""
    pattern = (cols, rows)
    object_template = np.zeros((rows * cols, 3), np.float32)
    object_template[:, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2) * square_size
    object_points, image_points = [], []
    image_size = None
    accepted = []

    paths = sorted(p for p in image_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"})
    if not paths:
        raise SystemExit(f"No supported images found in {image_dir}")

    for path in paths:
        image = cv2.imread(str(path))
        if image is None:
            print(f"Skip unreadable image: {path.name}")
            continue
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        image_size = (gray.shape[1], gray.shape[0])
        found, corners = cv2.findChessboardCorners(gray, pattern)
        if found:
            refined = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1),
                (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001))
            object_points.append(object_template.copy())
            image_points.append(refined)
            accepted.append(path.name)
            preview = image.copy()
            cv2.drawChessboardCorners(preview, pattern, refined, found)
            cv2.imwrite(str(output / f"corners_{path.stem}.jpg"), preview)
            print(f"Detected: {path.name}")
        else:
            print(f"No chessboard found: {path.name}")

    if len(object_points) < 3:
        raise SystemExit(f"Need at least 3 valid chessboard images; found {len(object_points)}")

    rms, matrix, distortion, rotations, translations = cv2.calibrateCamera(
        object_points, image_points, image_size, None, None)
    errors = []
    for i, obj in enumerate(object_points):
        projected, _ = cv2.projectPoints(obj, rotations[i], translations[i], matrix, distortion)
        errors.append(float(cv2.norm(image_points[i], projected, cv2.NORM_L2) / len(projected)))

    result = {
        "image_size_px": list(image_size), "inner_corners": [cols, rows],
        "square_size": square_size, "square_size_unit": "user-defined",
        "valid_images": accepted, "valid_image_count": len(accepted),
        "rms_reprojection_error_px": float(rms), "mean_reprojection_error_px": float(np.mean(errors)),
        "camera_matrix": matrix.tolist(), "distortion_coefficients": distortion.ravel().tolist(),
    }
    (output / "calibration.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    np.savez(output / "calibration.npz", camera_matrix=matrix, distortion_coefficients=distortion)

    source = cv2.imread(str(image_dir / accepted[0]))
    h, w = source.shape[:2]
    new_matrix, roi = cv2.getOptimalNewCameraMatrix(matrix, distortion, (w, h), 1, (w, h))
    corrected = cv2.undistort(source, matrix, distortion, None, new_matrix)
    x, y, rw, rh = roi
    if rw and rh:
        corrected = corrected[y:y + rh, x:x + rw]
    cv2.imwrite(str(output / "undistorted_example.jpg"), corrected)
    print(f"\nCalibration complete: {len(accepted)}/{len(paths)} images")
    print(f"RMS reprojection error: {rms:.4f} px")
    print(f"Results saved in: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Calibrate a camera from chessboard images.")
    parser.add_argument("--images", type=Path, default=Path("data"), help="Folder of calibration photos")
    parser.add_argument("--cols", type=int, default=9, help="Chessboard inner corners per row")
    parser.add_argument("--rows", type=int, default=6, help="Chessboard inner corners per column")
    parser.add_argument("--square-size", type=float, default=1.0, help="One square's side length")
    parser.add_argument("--output", type=Path, default=Path("results"), help="Output folder")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    calibrate(args.images, args.cols, args.rows, args.square_size, args.output)


if __name__ == "__main__":
    main()
