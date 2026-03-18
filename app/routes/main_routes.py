import os
import uuid
from flask import Blueprint, render_template, request, jsonify, current_app, session, send_from_directory, flash, redirect, url_for
from werkzeug.utils import secure_filename
from app.utils.auth import login_required
from app.utils.db import get_connection
from app.services.video_analyzer import SelfDevelopedVideoDetector
from app.services.report_service import PDFReportService


main_bp = Blueprint('main', __name__)

detector = SelfDevelopedVideoDetector()
report_service = PDFReportService()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


@main_bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')


@main_bp.route('/analyze', methods=['POST'])
@login_required
def analyze_video():
    if 'video' not in request.files:
        return jsonify({'success': False, 'message': '未检测到上传文件。'})

    file = request.files['video']
    if file.filename == '':
        return jsonify({'success': False, 'message': '请选择视频文件。'})

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': '仅支持 mp4/avi/mov/mkv/mpeg 视频格式。'})

    original_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{original_name}"
    save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
    file.save(save_path)

    try:
        analysis = detector.analyze(save_path)

        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    '''
                    INSERT INTO detection_records
                    (user_id, original_filename, stored_filename, file_size_mb, duration_sec, fps, frame_count,
                     spatial_score, temporal_score, frequency_score, fusion_score, confidence, result_label, reason_text)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ''',
                    (
                        session['user_id'], analysis.filename, unique_name,
                        analysis.file_size_mb, analysis.duration_sec, analysis.fps, analysis.frame_count,
                        analysis.spatial_score, analysis.temporal_score, analysis.frequency_score,
                        analysis.fusion_score, analysis.confidence, analysis.result_label, analysis.reason_text
                    )
                )
                record_id = cursor.lastrowid

                report_name = report_service.create_report(analysis, record_id)
                cursor.execute(
                    'UPDATE detection_records SET report_filename=%s WHERE id=%s',
                    (report_name, record_id)
                )
            conn.commit()
        finally:
            conn.close()

        return jsonify({
            'success': True,
            'message': '检测完成。',
            'data': {
                'filename': analysis.filename,
                'file_size_mb': analysis.file_size_mb,
                'duration_sec': analysis.duration_sec,
                'spatial_score': analysis.spatial_score,
                'temporal_score': analysis.temporal_score,
                'frequency_score': analysis.frequency_score,
                'fusion_score': analysis.fusion_score,
                'confidence': analysis.confidence,
                'result_label': analysis.result_label,
                'reason_text': analysis.reason_text
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'检测失败：{str(e)}'})


@main_bp.route('/history')
@login_required
def history():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                '''
                SELECT id, original_filename, file_size_mb, duration_sec, spatial_score, temporal_score,
                       frequency_score, fusion_score, confidence, result_label, report_filename, created_at
                FROM detection_records
                WHERE user_id=%s
                ORDER BY id DESC
                ''',
                (session['user_id'],)
            )
            records = cursor.fetchall()
    finally:
        conn.close()

    return render_template('history.html', records=records)


@main_bp.route('/download_report/<int:record_id>')
@login_required
def download_report(record_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'SELECT report_filename FROM detection_records WHERE id=%s AND user_id=%s',
                (record_id, session['user_id'])
            )
            record = cursor.fetchone()
    finally:
        conn.close()

    if not record or not record['report_filename']:
        flash('报告不存在。', 'danger')
        return redirect(url_for('main.history'))

    report_folder = os.path.abspath(current_app.config['REPORT_FOLDER'])
    return send_from_directory(report_folder, record['report_filename'], as_attachment=True)
