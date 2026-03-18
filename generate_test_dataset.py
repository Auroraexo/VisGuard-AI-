"""
生成 AI/伪造 测试视频（模糊、平滑、块效应）
输出到 test_dataset/fake/
"""
import os
import sys
import io
import cv2
import numpy as np

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

OUT_DIR = os.path.join(os.path.dirname(__file__), 'test_dataset')
W, H = 320, 180
FPS = 30
DURATION_SEC = 2
N_FRAMES = FPS * DURATION_SEC


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def write_video(path, frames, fps=FPS):
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(path, fourcc, fps, (W, H))
    for f in frames:
        out.write(f)
    out.release()


def gen_fake_like(n_videos=5):
    """模拟伪造视频：模糊、时序平滑、块效应"""
    ensure_dir(os.path.join(OUT_DIR, 'fake'))
    np.random.seed(123)
    for v in range(n_videos):
        frames = []
        base = np.random.randint(80, 180, (H, W), dtype=np.uint8)
        for i in range(N_FRAMES):
            f = base.copy()
            # 强高斯模糊 → 低 Laplacian，高 blur_score
            f = cv2.GaussianBlur(f, (15, 15), 5)
            # 轻微变化（模拟 AI 生成过于平滑）
            drift = np.random.randint(-3, 3, (H, W), dtype=np.int16)
            f = np.clip(f.astype(np.int16) + drift, 0, 255).astype(np.uint8)
            # 添加 8x8 块效应（模拟压缩/生成伪影）
            for by in range(0, H, 8):
                for bx in range(0, W, 8):
                    block_val = np.mean(f[by:by+8, bx:bx+8])
                    f[by:by+8, bx:bx+8] = np.clip(block_val + np.random.randint(-5, 5), 0, 255)
            if len(f.shape) == 2:
                f = cv2.cvtColor(f, cv2.COLOR_GRAY2BGR)
            frames.append(f)
        path = os.path.join(OUT_DIR, 'fake', f'fake_{v + 1}.mp4')
        write_video(path, frames)
        print(f'  生成: {path}')
    print(f'[OK] 生成 {n_videos} 个伪造类视频')


def main():
    print('=' * 60)
    print('生成 AI/伪造 测试视频')
    print('=' * 60)
    print(f'输出目录: {OUT_DIR}/fake/')
    print()
    gen_fake_like(5)
    print()
    print('=' * 60)
    print('完成')
    print('=' * 60)


if __name__ == '__main__':
    main()
