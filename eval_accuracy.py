"""
VisGuard 准确率评估脚本
- 读取 test_dataset/real/ 和 test_dataset/fake/ 中的标注视频
- 运行检测器，统计 TP/TN/FP/FN
- 输出准确率、精确率、召回率、F1
"""
import os
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app.services.video_analyzer import SelfDevelopedVideoDetector

TEST_DIR = os.path.join(os.path.dirname(__file__), 'test_dataset')
THRESHOLD = 0.50  # 融合分数 >= 0.50 判为伪造


def collect_labeled_videos():
    """收集标注视频: [(path, label), ...]  label: 0=真实, 1=伪造"""
    videos = []
    exts = {'.mp4', '.avi', '.mov', '.mkv', '.mpeg'}
    for label, subdir in [(0, 'real'), (1, 'fake')]:
        folder = os.path.join(TEST_DIR, subdir)
        if not os.path.isdir(folder):
            continue
        for f in os.listdir(folder):
            if os.path.splitext(f)[1].lower() in exts:
                videos.append((os.path.join(folder, f), label))
    return videos


def evaluate():
    videos = collect_labeled_videos()
    if not videos:
        print('未找到测试视频。请先运行: python generate_test_dataset.py')
        return

    detector = SelfDevelopedVideoDetector()
    results = []  # [(true_label, pred_label, fusion, path), ...]

    print('=' * 70)
    print('VisGuard 准确率评估')
    print('=' * 70)
    print(f'测试集: {TEST_DIR}')
    print(f'阈值: 融合分数 >= {THRESHOLD} → 伪造，< {THRESHOLD} → 真实')
    print('-' * 70)

    for path, true_label in videos:
        try:
            r = detector.analyze(path)
            pred_label = 1 if r.fusion_score >= THRESHOLD else 0
            results.append((true_label, pred_label, r.fusion_score, path))
            pred_str = '伪造' if pred_label else '真实'
            true_str = '伪造' if true_label else '真实'
            status = 'OK' if pred_label == true_label else 'ERR'
            print(f'  [{status}] {os.path.basename(path):30} 真={true_str} 预={pred_str} 融合={r.fusion_score:.4f}')
        except Exception as e:
            print(f'  [X] {os.path.basename(path):30} 错误: {e}')

    if not results:
        print('无有效结果')
        return

    # 统计
    TP = sum(1 for t, p, _, _ in results if t == 1 and p == 1)
    TN = sum(1 for t, p, _, _ in results if t == 0 and p == 0)
    FP = sum(1 for t, p, _, _ in results if t == 0 and p == 1)
    FN = sum(1 for t, p, _, _ in results if t == 1 and p == 0)

    n = len(results)
    accuracy = (TP + TN) / n if n else 0
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

    print('-' * 70)
    print('混淆矩阵:')
    print(f'              预测真实  预测伪造')
    print(f'  实际真实      TN={TN:3d}     FP={FP:3d}')
    print(f'  实际伪造      FN={FN:3d}     TP={TP:3d}')
    print()
    print('指标:')
    print(f'  准确率 (Accuracy)  = (TP+TN)/N = {TP+TN}/{n} = {accuracy:.2%}')
    print(f'  精确率 (Precision) = TP/(TP+FP) = {TP}/{TP+FP or 1} = {precision:.2%}')
    print(f'  召回率 (Recall)    = TP/(TP+FN) = {TP}/{TP+FN or 1} = {recall:.2%}')
    print(f'  F1 分数            = {f1:.2%}')
    print()
    print('说明: 若使用 generate_test_dataset.py 生成的合成数据，结果为算法对"设计特征"的响应。')
    print('      真实场景准确率需用真实拍摄视频与真实 AI/Deepfake 视频评估。')
    print('=' * 70)


if __name__ == '__main__':
    evaluate()
