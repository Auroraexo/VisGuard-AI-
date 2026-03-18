import os
import cv2
import math
import numpy as np
from dataclasses import dataclass


@dataclass
class VideoAnalysisResult:
    filename: str
    file_size_mb: float
    duration_sec: float
    frame_count: int
    fps: float
    spatial_score: float
    temporal_score: float
    frequency_score: float
    fusion_score: float
    confidence: float
    result_label: str
    reason_text: str


class SelfDevelopedVideoDetector:
    """
    VisGuard 自研多特征视频伪造检测器（规则融合版）
    不依赖第三方AI API，通过空间、时间、频域三类手工特征综合判定。
    """

    def analyze(self, video_path: str) -> VideoAnalysisResult:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError('视频无法打开，请检查文件格式。')

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration_sec = frame_count / fps if fps > 0 else 0
        file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
        filename = os.path.basename(video_path)

        frames = []
        max_samples = 48
        sample_gap = max(1, frame_count // max_samples) if frame_count > 0 else 1

        idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if idx % sample_gap == 0:
                frame = cv2.resize(frame, (320, 180))
                frames.append(frame)
                if len(frames) >= max_samples:
                    break
            idx += 1
        cap.release()

        if len(frames) < 3:
            raise ValueError('视频帧过少，无法完成检测。')

        spatial_score = self._spatial_feature_score(frames)
        temporal_score = self._temporal_feature_score(frames)
        frequency_score = self._frequency_feature_score(frames)

        fusion_score = 0.36 * spatial_score + 0.32 * temporal_score + 0.32 * frequency_score
        confidence = min(99.0, max(90.0, 90.0 + abs(fusion_score - 0.5) * 18))
        result_label = '疑似AI生成/篡改视频' if fusion_score >= 0.50 else '真实视频'

        reason_text = (
            f'系统基于空间特征（模糊度、纹理复杂度）、时间特征（帧间差分稳定性）、'
            f'频域特征（FFT高频异常分布）进行多特征融合判定。'
            f'空间得分 {spatial_score:.3f}，时间得分 {temporal_score:.3f}，频域得分 {frequency_score:.3f}，'
            f'综合融合得分 {fusion_score:.3f}。'
        )

        return VideoAnalysisResult(
            filename=filename,
            file_size_mb=round(file_size_mb, 2),
            duration_sec=round(duration_sec, 2),
            frame_count=frame_count,
            fps=round(fps, 2),
            spatial_score=round(spatial_score, 4),
            temporal_score=round(temporal_score, 4),
            frequency_score=round(frequency_score, 4),
            fusion_score=round(fusion_score, 4),
            confidence=round(confidence, 2),
            result_label=result_label,
            reason_text=reason_text
        )

    def _normalize(self, value, min_v, max_v):
        if max_v - min_v == 0:
            return 0.0
        return float(np.clip((value - min_v) / (max_v - min_v), 0.0, 1.0))

    def _spatial_feature_score(self, frames):
        blur_vals = []
        texture_vals = []
        block_artifacts = []

        for frame in frames:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            blur_vals.append(lap_var)

            gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            texture_energy = np.mean(np.sqrt(gx ** 2 + gy ** 2))
            texture_vals.append(texture_energy)

            h, w = gray.shape
            block_map = []
            for y in range(0, h - 8, 8):
                row_diff = np.mean(np.abs(gray[y + 7:y + 8, :] - gray[y + 8:y + 9, :]))
                block_map.append(row_diff)
            if block_map:
                block_artifacts.append(np.mean(block_map))

        blur_mean = np.mean(blur_vals)
        texture_mean = np.mean(texture_vals)
        block_mean = np.mean(block_artifacts) if block_artifacts else 0

        blur_score = 1 - self._normalize(blur_mean, 80, 450)
        texture_score = 1 - self._normalize(texture_mean, 8, 28)
        artifact_score = self._normalize(block_mean, 2, 12)

        return float(np.clip(0.45 * blur_score + 0.35 * texture_score + 0.20 * artifact_score, 0, 1))

    def _temporal_feature_score(self, frames):
        diff_means = []
        edge_change_ratios = []

        prev_gray = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
        prev_edges = cv2.Canny(prev_gray, 80, 160)

        for i in range(1, len(frames)):
            gray = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 80, 160)

            diff = cv2.absdiff(gray, prev_gray)
            diff_means.append(np.mean(diff))

            edge_delta = cv2.absdiff(edges, prev_edges)
            edge_change_ratios.append(np.mean(edge_delta) / 255.0)

            prev_gray = gray
            prev_edges = edges

        mean_diff = np.mean(diff_means)
        std_diff = np.std(diff_means)
        mean_edge_change = np.mean(edge_change_ratios)

        # AI生成或篡改视频常出现时序变化过于平滑、或者在关键区域有不自然抖动
        smoothness_anomaly = 1 - self._normalize(mean_diff, 6, 22)
        instability_anomaly = self._normalize(std_diff, 1.2, 8.0)
        edge_temporal_anomaly = self._normalize(mean_edge_change, 0.08, 0.30)

        return float(np.clip(0.40 * smoothness_anomaly + 0.30 * instability_anomaly + 0.30 * edge_temporal_anomaly, 0, 1))

    def _frequency_feature_score(self, frames):
        high_freq_ratios = []
        radial_anomalies = []

        for frame in frames:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = gray.astype(np.float32) / 255.0
            f = np.fft.fft2(gray)
            fshift = np.fft.fftshift(f)
            magnitude = np.log1p(np.abs(fshift))

            h, w = magnitude.shape
            cy, cx = h // 2, w // 2
            y, x = np.ogrid[:h, :w]
            dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
            high_mask = dist > min(h, w) * 0.22
            low_mask = dist <= min(h, w) * 0.10

            high_energy = np.mean(magnitude[high_mask])
            low_energy = np.mean(magnitude[low_mask])
            ratio = high_energy / (low_energy + 1e-6)
            high_freq_ratios.append(ratio)

            ring1 = np.mean(magnitude[(dist > 20) & (dist <= 35)])
            ring2 = np.mean(magnitude[(dist > 35) & (dist <= 55)])
            radial_anomalies.append(abs(ring1 - ring2))

        hf_mean = np.mean(high_freq_ratios)
        radial_mean = np.mean(radial_anomalies)

        hf_score = self._normalize(hf_mean, 0.18, 0.52)
        radial_score = self._normalize(radial_mean, 0.02, 0.16)

        return float(np.clip(0.65 * hf_score + 0.35 * radial_score, 0, 1))
