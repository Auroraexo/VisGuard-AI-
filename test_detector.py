"""
VisGuard 检测器测试脚本
- 稳定性测试：同一视频多次检测，结果应一致
- 批量测试：对指定目录下视频进行检测并汇总
- 无标注数据时，仅输出分数分布供参考
"""
import os
import sys
import io

# Windows 控制台 UTF-8 输出
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 确保项目根目录在 path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.video_analyzer import SelfDevelopedVideoDetector


def test_single(video_path: str, runs: int = 3) -> dict:
    """对单个视频进行多次检测，验证稳定性"""
    detector = SelfDevelopedVideoDetector()
    results = []
    for i in range(runs):
        r = detector.analyze(video_path)
        results.append({
            'spatial': r.spatial_score,
            'temporal': r.temporal_score,
            'frequency': r.frequency_score,
            'fusion': r.fusion_score,
            'label': r.result_label,
        })
    return results


def test_folder(folder: str) -> list:
    """对目录下所有视频进行检测"""
    detector = SelfDevelopedVideoDetector()
    exts = {'.mp4', '.avi', '.mov', '.mkv', '.mpeg'}
    videos = [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if os.path.splitext(f)[1].lower() in exts
    ]
    out = []
    for p in videos:
        try:
            r = detector.analyze(p)
            out.append({
                'path': p,
                'name': os.path.basename(p),
                'spatial': r.spatial_score,
                'temporal': r.temporal_score,
                'frequency': r.frequency_score,
                'fusion': r.fusion_score,
                'label': r.result_label,
            })
        except Exception as e:
            out.append({'path': p, 'name': os.path.basename(p), 'error': str(e)})
    return out


def main():
    print('=' * 60)
    print('VisGuard 检测器测试')
    print('=' * 60)

    # 1. 稳定性测试：对 uploads 中已有视频做 3 次检测
    uploads = os.path.join(os.path.dirname(__file__), 'uploads')
    if os.path.isdir(uploads):
        videos = [
            os.path.join(uploads, f)
            for f in os.listdir(uploads)
            if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.mpeg'))
        ]
        if videos:
            v = videos[0]
            print(f'\n[1] 稳定性测试：{os.path.basename(v)}（3 次）')
            rows = test_single(v, 3)
            for i, row in enumerate(rows, 1):
                print(f'    第{i}次: 空间={row["spatial"]:.4f} 时间={row["temporal"]:.4f} '
                      f'频域={row["frequency"]:.4f} 融合={row["fusion"]:.4f} → {row["label"]}')
            fusions = [r['fusion'] for r in rows]
            std = (max(fusions) - min(fusions)) if fusions else 0
            print(f'    融合分数波动: {std:.6f} {"[OK] 稳定" if std < 0.001 else "[!] 有波动"}')
        else:
            print('\n[1] uploads 目录下无视频，跳过稳定性测试')
    else:
        print('\n[1] uploads 目录不存在，跳过稳定性测试')

    # 2. 批量检测 uploads 下所有视频
    if os.path.isdir(uploads):
        all_videos = [
            os.path.join(uploads, f)
            for f in os.listdir(uploads)
            if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.mpeg'))
        ]
        if all_videos:
            print(f'\n[2] 批量检测（共 {len(all_videos)} 个视频）')
            print('-' * 60)
            for item in test_folder(uploads):
                if 'error' in item:
                    print(f"  [X] {item['name']}: {item['error']}")
                else:
                    print(f"  {item['name']}")
                    print(f"    空间={item['spatial']:.4f} 时间={item['temporal']:.4f} "
                          f"频域={item['frequency']:.4f} 融合={item['fusion']:.4f} → {item['label']}")
        else:
            print('\n[2] 无视频可批量检测')
    else:
        print('\n[2] 无 uploads 目录')

    # 3. 支持命令行指定目录
    if len(sys.argv) > 1:
        folder = sys.argv[1]
        if os.path.isdir(folder):
            print(f'\n[3] 指定目录检测: {folder}')
            print('-' * 60)
            for item in test_folder(folder):
                if 'error' in item:
                    print(f"  [X] {item['name']}: {item['error']}")
                else:
                    print(f"  {item['name']}: 融合={item['fusion']:.4f} → {item['label']}")
        else:
            print(f'\n[3] 目录不存在: {folder}')

    print('\n' + '=' * 60)
    print('说明：融合分数 >= 0.50 判为「疑似AI生成/篡改」，< 0.50 判为「真实」')
    print('本算法为规则融合，未用标注数据训练，准确率取决于阈值与视频类型。')
    print('=' * 60)


if __name__ == '__main__':
    main()
