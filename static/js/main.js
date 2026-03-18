function uploadVideo() {
    const fileInput = document.getElementById('videoInput');
    const progressBar = document.getElementById('progressBar');
    const resultBox = document.getElementById('resultBox');

    if (!fileInput || fileInput.files.length === 0) {
        alert('请先选择视频文件。');
        return;
    }

    const formData = new FormData();
    formData.append('video', fileInput.files[0]);

    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/analyze', true);

    xhr.upload.onprogress = function (event) {
        if (event.lengthComputable) {
            const percent = Math.round((event.loaded / event.total) * 100);
            progressBar.style.width = percent + '%';
            progressBar.innerText = percent + '%';
        }
    };

    xhr.onload = function () {
        if (xhr.status === 200) {
            const response = JSON.parse(xhr.responseText);
            if (response.success) {
                const d = response.data;
                resultBox.classList.remove('hidden');
                resultBox.innerHTML = `
                    <h3>检测结果</h3>
                    <div class="result-grid">
                        <div class="metric"><b>文件名</b>${d.filename}</div>
                        <div class="metric"><b>大小</b>${d.file_size_mb} MB</div>
                        <div class="metric"><b>时长</b>${d.duration_sec} 秒</div>
                        <div class="metric"><b>空间特征得分</b>${d.spatial_score}</div>
                        <div class="metric"><b>时间特征得分</b>${d.temporal_score}</div>
                        <div class="metric"><b>频域特征得分</b>${d.frequency_score}</div>
                        <div class="metric"><b>综合得分</b>${d.fusion_score}</div>
                        <div class="metric"><b>置信度</b>${d.confidence}%</div>
                        <div class="metric"><b>最终结果</b>${d.result_label}</div>
                    </div>
                    <div style="margin-top:16px;"><b>检测说明：</b>${d.reason_text}</div>
                `;
            } else {
                alert(response.message);
            }
        } else {
            alert('请求失败，请重试。');
        }
        setTimeout(() => {
            progressBar.style.width = '0%';
            progressBar.innerText = '0%';
        }, 1200);
    };

    xhr.onerror = function () {
        alert('网络异常，请检查后重试。');
    };

    xhr.send(formData);
}
