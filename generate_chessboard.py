"""Generate a printable chessboard calibration target (default: 10x7 squares)."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cols", type=int, default=10, help="Number of squares horizontally")
    parser.add_argument("--rows", type=int, default=7, help="Number of squares vertically")
    parser.add_argument("--square-px", type=int, default=100, help="Square width in pixels")
    parser.add_argument("--output", type=Path, default=Path("chessboard.png"))
    args = parser.parse_args()
    board = np.zeros((args.rows * args.square_px, args.cols * args.square_px), np.uint8)
    for y in range(args.rows):
        for x in range(args.cols):
            if (x + y) % 2 == 0:
                board[y*args.square_px:(y+1)*args.square_px, x*args.square_px:(x+1)*args.square_px] = 255
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(args.output), board):
        raise SystemExit(f"Could not write {args.output}")
    print(f"Saved {args.output} ({args.cols}x{args.rows} squares)")


if __name__ == "__main__":
    main()
