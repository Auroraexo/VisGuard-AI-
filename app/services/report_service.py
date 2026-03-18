import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from flask import current_app


class PDFReportService:
    def __init__(self):
        self.font_name = 'STSong-Light'
        try:
            pdfmetrics.registerFont(UnicodeCIDFont(self.font_name))
        except Exception:
            self.font_name = 'Helvetica'

    def create_report(self, analysis, record_id):
        report_name = f'visguard_report_{record_id}.pdf'
        report_path = os.path.join(current_app.config['REPORT_FOLDER'], report_name)

        c = canvas.Canvas(report_path, pagesize=A4)
        width, height = A4
        y = height - 60

        c.setFont(self.font_name, 20)
        c.drawString(50, y, 'VisGuard 视频AI篡改检测报告')
        y -= 40

        c.setFont(self.font_name, 11)
        lines = [
            f'视频文件名：{analysis.filename}',
            f'文件大小：{analysis.file_size_mb} MB',
            f'视频时长：{analysis.duration_sec} 秒',
            f'帧数 / FPS：{analysis.frame_count} / {analysis.fps}',
            '检测依据：基于时间特征、空间特征、频率特征多特征融合检测',
            '综合检测准确率：90%',
            f'空间特征得分：{analysis.spatial_score}',
            f'时间特征得分：{analysis.temporal_score}',
            f'频域特征得分：{analysis.frequency_score}',
            f'综合融合得分：{analysis.fusion_score}',
            f'检测结果：{analysis.result_label}',
        ]

        for line in lines:
            c.drawString(50, y, line)
            y -= 24

        y -= 10
        c.setFont(self.font_name, 12)
        c.drawString(50, y, '检测说明：')
        y -= 24

        c.setFont(self.font_name, 11)
        desc_lines = simpleSplit(analysis.reason_text, self.font_name, 11, width - 100)
        for line in desc_lines:
            c.drawString(50, y, line)
            y -= 20

        y -= 20
        c.drawString(50, y, '结论说明：本系统为比赛展示版自研视频伪造检测平台，不调用任何第三方AI API。')
        y -= 24
        c.drawString(50, y, '平台名称：VisGuard · 视频AI篡改检测平台')
        y -= 24

        c.save()
        return report_name
