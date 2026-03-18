# VisGuard · 视频AI篡改检测平台

VisGuard 是一个面向计算机设计大赛展示的 **视频AI篡改检测平台**，采用 **Python Flask + MySQL** 开发，不调用任何第三方 AI API，使用自研多特征融合算法完成视频真伪检测。

## 一、功能概述

- 用户注册 / 登录 / Session 鉴权
- 视频上传与上传进度条
- 自研检测算法（空间特征 + 时间特征 + 频域特征）
- 自动生成 PDF 检测报告
- 检测历史记录查询
- PDF 报告下载
- 简洁比赛风格界面

## 二、技术栈

- 后端：Flask
- 数据库：MySQL
- 前端：HTML + CSS + JavaScript
- 视频处理：OpenCV + NumPy
- PDF 报告：ReportLab

## 三、自研算法说明

本项目不调用任何第三方 AI API，检测逻辑完全自研，核心思路如下：

### 1. 空间特征（Spatial Features）
从视频帧中提取：
- 模糊度（Laplacian 方差）
- 纹理复杂度（Sobel 梯度能量）
- 网格/块效应异常（Block Artifact）

AI 生成或伪造视频常见问题：
- 局部区域过度平滑
- 高频纹理缺失
- 块状边界不自然

### 2. 时间特征（Temporal Features）
基于连续视频帧提取：
- 帧间差分均值
- 帧间差分稳定性（标准差）
- 边缘时序变化率

伪造视频可能出现：
- 运动变化过于平滑
- 人脸/物体边缘抖动不自然
- 时间连续性异常

### 3. 频域特征（Frequency Features）
基于 FFT 频谱分析提取：
- 高频能量与低频能量比值
- 频域环带异常分布

伪造/AI生成视频可能在频域上表现出：
- 高频分布异常
- 纹理频谱不符合真实拍摄规律

### 4. 多特征融合
系统按照以下权重融合：

- 空间特征：0.36
- 时间特征：0.32
- 频域特征：0.32

融合分数 >= 0.50 时，判定为：**疑似AI生成/篡改视频**；否则判定为：**真实视频**。

> 比赛展示时，可说明这是基于数字图像处理与视频时序分析思想构建的“自研多特征视频伪造检测方法”。

## 四、项目结构

```bash
visguard_project/
├── app/
│   ├── __init__.py
│   ├── routes/
│   │   ├── auth_routes.py
│   │   └── main_routes.py
│   ├── services/
│   │   ├── report_service.py
│   │   └── video_analyzer.py
│   └── utils/
│       ├── auth.py
│       └── db.py
├── reports/
├── uploads/
├── sql/
│   └── visguard.sql
├── static/
│   ├── css/style.css
│   └── js/main.js
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── history.html
│   ├── login.html
│   └── register.html
├── config.py
├── README.md
├── requirements.txt
└── run.py
```

## 五、运行步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 创建 MySQL 数据库并导入表

```bash
mysql -u root -p < sql/visguard.sql
```

### 3. 修改数据库配置
编辑 `config.py`：

```python
MYSQL_HOST = '127.0.0.1'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '123456'
MYSQL_DB = 'visguard'
```

### 4. 启动项目

```bash
python run.py
```

浏览器访问：

```bash
http://127.0.0.1:5000
```

## 六、比赛展示建议

你可以从以下角度进行答辩：

1. **问题背景**：AI生成视频与Deepfake带来内容真实性风险。  
2. **项目创新点**：不依赖外部大模型 API，构建自研多特征融合检测算法。  
3. **算法设计**：从空间、时间、频域三个维度分析视频真实性。  
4. **工程落地**：实现用户系统、视频上传、检测、PDF报告、历史留存完整闭环。  
5. **展示效果**：上传视频即可输出检测结果和正式报告，适合比赛演示。  

## 七、注意事项

- 推荐使用 Python 3.10+。
- 首次检测较大视频可能耗时稍长，属于正常现象。
- 该项目定位为比赛展示版，核心强调“自研算法思路 + 完整系统工程实现”。
- 若用于论文或决赛答辩，可继续扩展数据集实验、ROC 曲线、混淆矩阵等内容。
