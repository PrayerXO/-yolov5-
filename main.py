import sys
import cv2
import torch
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                           QPushButton, QLabel, QFileDialog, QComboBox, QLineEdit,
                           QGridLayout, QMessageBox, QFrame, QProgressBar, QSpinBox,
                           QTabWidget, QTextEdit, QGraphicsDropShadowEffect, QScrollArea, QSizePolicy,
                           QDialog)
from PyQt6.QtGui import (QPixmap, QImage, QFont, QPalette, QColor, QIcon, QPainter, 
                        QLinearGradient, QPainterPath, QBrush, QPen)
from PyQt6.QtCore import (Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize, 
                         QPoint, QRectF, QPointF, QVariantAnimation, QSequentialAnimationGroup)
import os
from datetime import datetime
import time
from functools import partial
import requests
import base64
from io import BytesIO
from PIL import Image
import numpy as np

class AnimatedGradientBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.gradient_offset = 0
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.update_gradient)
        self.animation_timer.start(50)
        
        # 更新为薄荷绿配色
        self.gradient_colors = [
            QColor("#8AEBC7"),  # 浅薄荷绿
            QColor("#7DDAB7"),  # 薄荷绿
            QColor("#6BC9A7"),  # 深薄荷绿
            QColor("#5AB897"),  # 暗薄荷绿
        ]
        
    def update_gradient(self):
        self.gradient_offset = (self.gradient_offset + 1) % 360
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 创建渐变
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        
        # 计算动态颜色位置
        for i, color in enumerate(self.gradient_colors):
            pos = (i / (len(self.gradient_colors) - 1) + self.gradient_offset / 360) % 1.0
            gradient.setColorAt(pos, color)
        
        # 填充背景
        painter.fillRect(self.rect(), QBrush(gradient))
        
        # 绘制装饰性图案
        pen = QPen(QColor(255, 255, 255, 15))
        pen.setWidth(2)
        painter.setPen(pen)
        
        # 绘制回收标志图案
        size = min(self.width(), self.height()) * 0.4
        center = QPointF(self.width() * 0.8, self.height() * 0.2)
        painter.save()
        painter.translate(center)
        painter.rotate(self.gradient_offset)
        
        path = QPainterPath()
        path.moveTo(-size/2, -size/2)
        path.arcTo(-size/2, -size/2, size, size, 0, 360)
        path.moveTo(0, -size/3)
        path.lineTo(size/3, 0)
        path.lineTo(0, size/3)
        path.lineTo(-size/3, 0)
        path.lineTo(0, -size/3)
        
        painter.drawPath(path)
        painter.restore()

class ModernButton(QPushButton):
    def __init__(self, text="", icon_path=None, parent=None):
        super().__init__(text, parent)
        if icon_path:
            self.setIcon(QIcon(icon_path))
            self.setIconSize(QSize(24, 24))
        
        # 更新为薄荷绿风格
        self.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 220);
                color: #2E7D32;
                border: none;
                border-radius: 15px;
                padding: 12px 20px;
                font-size: 16px;
                font-weight: bold;
                text-align: left;
                padding-left: 45px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 255);
                color: #1B5E20;
            }
            QPushButton:pressed {
                background-color: rgba(240, 240, 240, 220);
                color: #1B5E20;
            }
            QPushButton:disabled {
                background-color: rgba(200, 200, 200, 180);
                color: #666666;
            }
        """)
        
        self.setMinimumHeight(50)
        
        # 添加阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

class StatusIndicator(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(12, 12)
        self.setStatus("inactive")

    def setStatus(self, status):
        color = {
            "active": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336",
            "inactive": "#9e9e9e"
        }.get(status, "#9e9e9e")
        
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {color};
                border-radius: 6px;
                border: 1px solid #ffffff;
            }}
        """)

class DetectionPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 设置固定高度
        self.setFixedHeight(200)
        
        # 更新为薄荷绿风格
        self.setStyleSheet("""
            DetectionPanel {
                background-color: rgba(255, 255, 255, 240);
                border-radius: 20px;
                padding: 10px;
            }
            QLabel {
                color: #2E7D32;
                font-size: 14px;
                font-weight: bold;
            }
            QComboBox {
                background-color: rgba(255, 255, 255, 220);
                color: #2E7D32;
                padding: 2px 5px;
                border: 1px solid #8AEBC7;
                border-radius: 8px;
                font-size: 12px;
                min-height: 20px;
                max-height: 20px;
                min-width: 120px;
                max-width: 120px;
            }
            QComboBox:hover {
                border-color: #6BC9A7;
                background-color: rgba(255, 255, 255, 255);
            }
            QSpinBox {
                background-color: rgba(255, 255, 255, 220);
                color: #2E7D32;
                padding: 2px 5px;
                border: 1px solid #8AEBC7;
                border-radius: 8px;
                font-size: 12px;
                min-height: 20px;
                max-height: 20px;
                min-width: 60px;
                max-width: 60px;
            }
            QSpinBox:hover {
                border-color: #6BC9A7;
                background-color: rgba(255, 255, 255, 255);
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)  # 增加垂直间距
        layout.setContentsMargins(15, 10, 15, 10)
        
        # 标题区域
        title_layout = QHBoxLayout()
        title = QLabel("检测控制面板")
        title.setStyleSheet("""
            QLabel {
                color: #2E7D32;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        # 检测模式选择
        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(10)  # 增加水平间距
        mode_label = QLabel("检测模式:")
        mode_label.setFixedWidth(70)  # 固定标签宽度
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["图片检测", "视频检测", "实时检测"])
        mode_layout.addWidget(mode_label)
        mode_layout.addWidget(self.mode_combo)
        mode_layout.addStretch()  # 添加弹性空间
        layout.addLayout(mode_layout)
        
        # 参数设置
        params_layout = QHBoxLayout()
        params_layout.setSpacing(10)  # 增加水平间距
        conf_label = QLabel("置信度阈值:")
        conf_label.setFixedWidth(70)  # 固定标签宽度
        self.conf_spinbox = QSpinBox()
        self.conf_spinbox.setRange(1, 100)
        self.conf_spinbox.setValue(40)
        self.conf_spinbox.setSuffix("%")
        params_layout.addWidget(conf_label)
        params_layout.addWidget(self.conf_spinbox)
        params_layout.addStretch()  # 添加弹性空间
        layout.addLayout(params_layout)
        
        # 状态指示器
        status_layout = QHBoxLayout()
        self.status_indicator = StatusIndicator()
        self.status_indicator.setFixedSize(16, 16)  # 稍微减小指示器大小
        status_label = QLabel("系统状态:")
        status_layout.addWidget(status_label)
        status_layout.addWidget(self.status_indicator)
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #4CAF50;
                border-radius: 8px;
                text-align: center;
                background-color: rgba(30, 30, 30, 180);
                min-height: 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        layout.addStretch()

    def update_confidence(self, value):
        """更新置信度阈值"""
        if hasattr(self, 'parent') and self.parent() is not None:
            self.parent().model.conf = value / 100.0
        self.progress_bar.setValue(value)
        self.status_indicator.setStatus("active")

class ResultPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 更新为薄荷绿风格
        self.setStyleSheet("""
            ResultPanel {
                background-color: rgba(255, 255, 255, 240);
                border-radius: 20px;
                padding: 20px;
            }
            QTabWidget::pane {
                border: none;
                background-color: transparent;
            }
            QTabBar::tab {
                background-color: rgba(255, 255, 255, 220);
                color: #2E7D32;
                padding: 12px 24px;
                margin-right: 2px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                font-size: 16px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #8AEBC7;
                color: #1B5E20;
            }
            QTextEdit {
                background-color: rgba(255, 255, 255, 220);
                color: #2E7D32;
                border: 2px solid #8AEBC7;
                border-radius: 10px;
                padding: 15px;
                font-size: 16px;
                line-height: 1.6;
            }
        """)
        
        # 添加阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 5)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建选项卡
        self.tab_widget = QTabWidget()
        
        # 检测结果选项卡
        results_tab = QWidget()
        results_layout = QVBoxLayout(results_tab)
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        results_layout.addWidget(self.results_text)
        
        # 统计信息选项卡
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)
        
        self.tab_widget.addTab(results_tab, "检测结果")
        self.tab_widget.addTab(stats_tab, "统计信息")
        
        layout.addWidget(self.tab_widget)

class CategoryDisplay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 设置最小高度
        self.setMinimumHeight(500)  # 增加分类显示区域的高度
        
        self.setStyleSheet("""
            CategoryDisplay {
                background-color: rgba(255, 255, 255, 240);
                border-radius: 20px;
                padding: 15px;
            }
            QLabel {
                color: #2E7D32;
                font-size: 16px;
                font-weight: bold;
            }
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 100);
                width: 10px;
                    border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #8AEBC7;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                background: none;
            }
            QScrollBar:horizontal {
                background: rgba(255, 255, 255, 100);
                height: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:horizontal {
                background: #8AEBC7;
                border-radius: 5px;
                min-width: 20px;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                background: none;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        
        # 创建内容容器
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(15)
        content_layout.setContentsMargins(15, 15, 15, 15)
        
        # 顶部标题栏
        title_bar = QFrame()
        title_bar.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 220);
                border-radius: 15px;
                padding: 5px;
            }
        """)
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(10, 5, 10, 5)
        
        # 左侧图标
        icon_label = QLabel()
        icon_pixmap = QPixmap("icons/recycle.png")
        icon_label.setPixmap(icon_pixmap.scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        title_layout.addWidget(icon_label)
        
        # 标题文字
        title_label = QLabel("垃圾分类")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E7D32;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        content_layout.addWidget(title_bar)
        
        # 垃圾桶图标区域
        bins_frame = QFrame()
        bins_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 200);
                border-radius: 15px;
                padding: 10px;
            }
        """)
        bins_layout = QHBoxLayout(bins_frame)
        bins_layout.setSpacing(10)
        
        # 添加三个垃圾桶
        bin_colors = [
            ("#FFB300", "塑胶玻璃", "icons/plastic.png"),
            ("#4CAF50", "垃圾分类", "icons/recycle.png"),
            ("#F44336", "垃圾分类", "icons/trash.png")
        ]
        
        for color, text, icon_path in bin_colors:
            bin_container = QFrame()
            bin_container.setFixedHeight(100)  # 设置固定高度
            bin_container.setStyleSheet(f"""
                QFrame {{
                    background-color: {color};
                    border-radius: 10px;
                    padding: 5px;
                }}
                QLabel {{
                    color: white;
                    font-size: 14px;
                }}
            """)
            bin_layout = QVBoxLayout(bin_container)
            bin_layout.setSpacing(5)
            
            # 图标
            icon_label = QLabel()
            icon_pixmap = QPixmap(icon_path)
            icon_label.setPixmap(icon_pixmap.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            bin_layout.addWidget(icon_label)
            
            # 文字
            text_label = QLabel(text)
            text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            bin_layout.addWidget(text_label)
            
            bins_layout.addWidget(bin_container)
        
        content_layout.addWidget(bins_frame)
        
        # 分类图标区域
        icons_frame = QFrame()
        icons_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 200);
                border-radius: 15px;
                padding: 15px;
            }
        """)
        icons_layout = QGridLayout(icons_frame)
        icons_layout.setSpacing(15)  # 增加间距
        
        # 添加分类图标（12个类别）
        categories = [
            ("电池\nBattery", "icons/battery.png"),
            ("生物制品\nBiological", "icons/biological.png"),
            ("棕色玻璃\nBrown Glass", "icons/glass.png"),
            ("纸板\nCardboard", "icons/cardboard.png"),
            ("衣物\nClothes", "icons/clothes.png"),
            ("绿色玻璃\nGreen Glass", "icons/glass.png"),
            ("金属\nMetal", "icons/metal.png"),
            ("纸张\nPaper", "icons/paper.png"),
            ("塑料\nPlastic", "icons/plastic.png"),
            ("鞋子\nShoes", "icons/shoes.png"),
            ("其他垃圾\nTrash", "icons/trash.png"),
            ("白色玻璃\nWhite Glass", "icons/glass.png")
        ]
        
        # 分类科普信息字典
        self.category_info = {
            "电池": {
                "title": "电池回收知识",
                "content": """电池属于有害垃圾，需要特殊处理。
• 常见类型：碱性电池、锂电池、铅酸电池等
• 危害：含有重金属等有害物质
• 处理方式：
  - 单独收集，不要与其他垃圾混放
  - 送至专门的回收点
  - 避免挤压和高温
• 环保建议：
  - 优先使用充电电池
  - 正确储存，延长使用寿命"""
            },
            "生物制品": {
                "title": "生物制品处理指南",
                "content": """生物制品需要谨慎处理，以防止污染。
• 包括：过期药品、医疗废物等
• 注意事项：
  - 不可直接丢弃
  - 需要专业处理
  - 避免接触皮肤
• 正确处理：
  - 送至医疗废物回收点
  - 使用专门的收集容器
  - 保持密封"""
            },
            "棕色玻璃": {
                "title": "棕色玻璃回收指南",
                "content": """棕色玻璃具有特殊的回收价值。
• 主要用途：药品包装、啤酒瓶等
• 特点：
  - 能够阻挡紫外线
  - 保护内容物
• 回收方式：
  - 清洗干净
  - 去除标签
  - 分类回收
• 环保价值：
  - 100%可回收
  - 节省能源和资源"""
            },
            "纸板": {
                "title": "纸板回收指南",
                "content": """纸板是最常见的可回收物之一。
• 常见类型：
  - 快递包装箱
  - 商品包装盒
  - 食品包装盒
• 回收准备：
  - 去除胶带和金属扣
  - 折叠压平节省空间
  - 保持干燥避免受潮
• 环保价值：
  - 减少树木砍伐
  - 节约生产能源
  - 减少垃圾填埋"""
            },
            "衣物": {
                "title": "衣物回收与处理",
                "content": """旧衣物可以循环利用，造福他人。
• 回收类型：
  - 完好可穿衣物
  - 破损衣物
  - 床上用品
• 处理建议：
  - 完好衣物可捐赠
  - 破损衣物可制作抹布
  - 清洗干净后回收
• 环保意义：
  - 减少资源浪费
  - 帮助需要的人
  - 减少环境污染"""
            },
            "绿色玻璃": {
                "title": "绿色玻璃处理指南",
                "content": """绿色玻璃是特殊的可回收资源。
• 主要来源：
  - 饮料瓶
  - 食品包装
  - 装饰用品
• 回收要求：
  - 按颜色分类
  - 清洗干净
  - 去除瓶盖和标签
• 回收价值：
  - 可重复熔化使用
  - 节约原材料
  - 减少能源消耗"""
            },
            "金属": {
                "title": "金属回收指南",
                "content": """金属是重要的可回收资源。
• 常见种类：
  - 铁制品
  - 铝制品
  - 不锈钢制品
• 回收准备：
  - 清理干净
  - 压扁节省空间
  - 分类存放
• 回收价值：
  - 高回收价值
  - 可无限次回收
  - 节约矿产资源"""
            },
            "纸张": {
                "title": "纸张回收知识",
                "content": """纸张是最基础的可回收物。
• 可回收类型：
  - 报纸杂志
  - 办公用纸
  - 书籍
• 回收要求：
  - 保持干燥
  - 去除污渍
  - 分类堆放
• 环保效益：
  - 保护森林资源
  - 减少水资源消耗
  - 降低环境污染"""
            },
            "塑料": {
                "title": "塑料回收指南",
                "content": """塑料需要正确分类回收。
• 常见类型：
  - PET饮料瓶
  - PE包装袋
  - PP塑料制品
• 回收准备：
  - 清洗干净
  - 压扁节省空间
  - 按材质分类
• 环保建议：
  - 减少使用
  - 优先可降解材料
  - 循环使用"""
            },
            "鞋子": {
                "title": "鞋子回收处理",
                "content": """旧鞋也是可回收资源。
• 处理方式：
  - 完好可捐赠
  - 破损可回收
  - 分类处理
• 回收准备：
  - 清洗干净
  - 配对放置
  - 分类存放
• 环保建议：
  - 适度购买
  - 及时修补
  - 循环利用"""
            },
            "其他垃圾": {
                "title": "其他垃圾处理指南",
                "content": """其他垃圾是指难以回收的生活垃圾。
• 常见物品：
  - 污染的包装
  - 复合材质物品
  - 破损物品
• 处理原则：
  - 确保安全处置
  - 减少产生量
  - 适当分类
• 注意事项：
  - 避免混入可回收物
  - 确保密封包装
  - 定期清理"""
            },
            "白色玻璃": {
                "title": "白色玻璃回收指南",
                "content": """白色玻璃是重要的可回收资源。
• 主要来源：
  - 玻璃器皿
  - 化妆品瓶
  - 食品包装
• 回收要求：
  - 清洗干净
  - 去除标签
  - 避免破碎
• 回收价值：
  - 可完全回收
  - 质量不降低
  - 节约能源"""
            }
        }
        
        # 初始化 deepseek_analysis 字典
        self.deepseek_analysis = {
            'classification': None,
            'report': None,
            'suggestion': None
        }
        
        for i, (text, icon_path) in enumerate(categories):
            # 创建一个带边框的容器
            border_container = QFrame()
            border_container.setStyleSheet("""
                QFrame {
                    background-color: rgba(255, 255, 255, 240);
                    border: 2px solid #8AEBC7;
                    border-radius: 15px;
                    padding: 10px;
                }
                QFrame:hover {
                    background-color: rgba(138, 235, 199, 0.2);
                    border: 2px solid #4CAF50;
                }
            """)
            border_container.setCursor(Qt.CursorShape.PointingHandCursor)
            border_layout = QVBoxLayout(border_container)
            border_layout.setSpacing(8)
            border_layout.setContentsMargins(10, 10, 10, 10)
            
            # 分别显示中文和英文
            chinese, english = text.split('\n')
            
            # 中文标签
            chinese_label = QLabel(chinese)
            chinese_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chinese_label.setStyleSheet("""
                font-size: 16px;
                font-weight: bold;
                color: #2E7D32;
            """)
            border_layout.addWidget(chinese_label)
            
            # 英文标签
            english_label = QLabel(english)
            english_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            english_label.setStyleSheet("""
                font-size: 14px;
                color: #2E7D32;
                font-style: italic;
            """)
            border_layout.addWidget(english_label)
            
            # 为容器添加点击事件
            border_container.mousePressEvent = lambda e, category=chinese: self.show_category_info(category)
            
            # 使用3列网格布局
            icons_layout.addWidget(border_container, i // 3, i % 3)
        
        # 设置列的拉伸因子，使其均匀分布
        for i in range(3):
            icons_layout.setColumnStretch(i, 1)
        
        content_layout.addWidget(icons_frame)
        
        # 底部按钮
        buttons_layout = QHBoxLayout()
        
        # 创建报告和建议按钮
        self.report_button = QPushButton("报告")
        self.suggest_button = QPushButton("建议")
        
        for button in [self.report_button, self.suggest_button]:
            button.setFixedHeight(40)
            button.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 220);
                    border-radius: 10px;
                    padding: 8px 15px;
                    color: #2E7D32;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 255);
                }
            """)
            buttons_layout.addWidget(button)
        
        # 连接按钮点击事件
        self.report_button.clicked.connect(self.show_report)
        self.suggest_button.clicked.connect(self.show_suggestion)
        
        content_layout.addLayout(buttons_layout)
        
        # 设置滚动区域的内容
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

    def show_report(self):
        """显示垃圾分类报告"""
        try:
            report_dialog = QDialog(self)
            report_dialog.setWindowTitle("垃圾分类报告")
            report_dialog.setMinimumSize(600, 800)
            
            # 创建主布局
            main_layout = QVBoxLayout(report_dialog)
            main_layout.setContentsMargins(0, 0, 0, 0)
            
            # 创建滚动区域
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            
            # 创建内容容器
            content_widget = QWidget()
            content_layout = QVBoxLayout(content_widget)
            content_layout.setContentsMargins(20, 20, 20, 20)
            content_layout.setSpacing(10)
            
            # 创建文本显示区域
            text_label = QLabel()
            text_label.setWordWrap(True)
            text_label.setTextFormat(Qt.TextFormat.PlainText)
            
            # 使用 DeepSeek 分析结果或默认报告
            report_content = self.deepseek_analysis['report'] if self.deepseek_analysis['report'] else """垃圾分类检测报告
===========================

暂无智能分析结果，请先进行图片检测。"""
            
            text_label.setText(report_content)
            text_label.setStyleSheet("""
                QLabel {
                    color: #2E7D32;
                    font-size: 14px;
                    font-family: 'Microsoft YaHei UI', 'Consolas', monospace;
                    padding: 20px;
                    background-color: white;
                    border-radius: 10px;
                }
            """)
            
            # 将文本标签添加到内容布局
            content_layout.addWidget(text_label)
            
            # 设置滚动区域的内容
            scroll.setWidget(content_widget)
            
            # 设置滚动条样式
            scroll.setStyleSheet("""
                QScrollArea {
                    border: none;
                    background-color: white;
                }
                QScrollBar:vertical {
                    border: none;
                    background: #f0f0f0;
                    width: 8px;
                    margin: 0px;
                }
                QScrollBar::handle:vertical {
                    background: #8AEBC7;
                    min-height: 20px;
                    border-radius: 4px;
                }
                QScrollBar::add-line:vertical {
                    height: 0px;
                }
                QScrollBar::sub-line:vertical {
                    height: 0px;
                }
                QScrollBar:horizontal {
                    border: none;
                    background: #f0f0f0;
                    height: 8px;
                    margin: 0px;
                }
                QScrollBar::handle:horizontal {
                    background: #8AEBC7;
                    min-width: 20px;
                    border-radius: 4px;
                }
                QScrollBar::add-line:horizontal {
                    width: 0px;
                }
                QScrollBar::sub-line:horizontal {
                    width: 0px;
                }
            """)
            
            # 添加滚动区域到主布局
            main_layout.addWidget(scroll)
            
            # 创建底部按钮容器
            button_container = QWidget()
            button_layout = QHBoxLayout(button_container)
            button_layout.setContentsMargins(20, 10, 20, 10)
            
            # 添加关闭按钮
            close_button = QPushButton("关闭")
            close_button.setStyleSheet("""
                QPushButton {
                    background-color: #8AEBC7;
                    border: none;
                    border-radius: 5px;
                    padding: 8px 16px;
                    color: white;
                    font-weight: bold;
                    min-width: 100px;
                }
                QPushButton:hover {
                    background-color: #4CAF50;
                }
            """)
            close_button.clicked.connect(report_dialog.accept)
            button_layout.addStretch()
            button_layout.addWidget(close_button)
            
            # 添加按钮容器到主布局
            main_layout.addWidget(button_container)
            
            # 设置对话框样式
            report_dialog.setStyleSheet("""
                QDialog {
                    background-color: white;
                }
            """)
            
            # 安装事件过滤器
            scroll.viewport().installEventFilter(self)
            
            # 显示对话框
            report_dialog.exec()
            
        except Exception as e:
            print(f"显示报告时出错: {str(e)}")

    def eventFilter(self, obj, event):
        """事件过滤器"""
        try:
            if event.type() == event.Type.Wheel:
                # 如果是滚轮事件，确保事件在正确的部件上处理
                if isinstance(obj, QWidget) and obj.parent() and isinstance(obj.parent(), QScrollArea):
                    return False  # 让滚动区域处理事件
            return super().eventFilter(obj, event)
        except Exception as e:
            print(f"事件过滤器出错: {str(e)}")
            return False

    def show_suggestion(self):
        """显示垃圾分类建议"""
        suggest_dialog = QDialog(self)
        suggest_dialog.setWindowTitle("垃圾分类建议")
        suggest_dialog.setMinimumSize(600, 800)  # 设置最小窗口大小
        
        # 创建垂直布局
        layout = QVBoxLayout(suggest_dialog)
        
        # 创建滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # 创建内容容器
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        
        # 创建文本显示区域
        text_label = QLabel()
        text_label.setWordWrap(True)  # 启用自动换行
        text_label.setTextFormat(Qt.TextFormat.PlainText)  # 使用纯文本格式以保持格式
        
        # 使用 deepseek_analysis 中的建议或显示默认建议
        suggest_content = self.deepseek_analysis['suggestion'] if self.deepseek_analysis['suggestion'] else """垃圾分类优化建议
===========================

1. 分类准则
--------------------------
• 准确分类：
  - 仔细辨别物品材质
  - 按照指引正确分类
  - 遵循当地分类标准

2. 处理建议
--------------------------
• 基本步骤：
  - 清洁处理后分类
  - 确保干湿分离
  - 压缩减小体积

3. 环保提示
--------------------------
• 减量建议：
  - 优先使用环保产品
  - 避免过度包装
  - 物尽其用，循环使用

4. 注意事项
--------------------------
• 安全提醒：
  - 危险物品单独处理
  - 遵守收集时间
  - 保持环境整洁

请先进行图片检测以获取针对性建议。"""
        
        text_label.setText(suggest_content)
        text_label.setStyleSheet("""
            QLabel {
                color: #2E7D32;
                font-size: 14px;
                font-family: 'Microsoft YaHei UI', 'Consolas', monospace;
                padding: 20px;
                background-color: white;
            }
        """)
        
        # 将文本标签添加到内容布局
        content_layout.addWidget(text_label)
        content_layout.addStretch()
        
        # 设置滚动区域的内容
        scroll.setWidget(content_widget)
        
        # 设置滚动条样式
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: white;
            }
            QScrollBar:vertical {
                border: none;
                background: #f0f0f0;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #8AEBC7;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::add-line:vertical {
                height: 0px;
            }
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar:horizontal {
                border: none;
                background: #f0f0f0;
                height: 10px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background: #8AEBC7;
                min-width: 20px;
                border-radius: 5px;
            }
            QScrollBar::add-line:horizontal {
                width: 0px;
            }
            QScrollBar::sub-line:horizontal {
                width: 0px;
            }
        """)
        
        # 添加滚动区域到主布局
        layout.addWidget(scroll)
        
        # 添加关闭按钮
        button_box = QHBoxLayout()
        close_button = QPushButton("关闭")
        close_button.setStyleSheet("""
                QPushButton {
                background-color: #8AEBC7;
                border: none;
                    border-radius: 5px;
                padding: 8px 16px;
                color: white;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #4CAF50;
                }
            """)
        close_button.clicked.connect(suggest_dialog.accept)
        button_box.addStretch()
        button_box.addWidget(close_button)
        layout.addLayout(button_box)
        
        # 设置对话框样式
        suggest_dialog.setStyleSheet("""
            QDialog {
                background-color: white;
            }
        """)
        
        suggest_dialog.exec()

    def show_category_info(self, category):
        """显示分类科普信息"""
        if category in self.category_info:
            info = self.category_info[category]
            
            # 创建对话框
            info_dialog = QDialog(self)
            info_dialog.setWindowTitle(info["title"])
            info_dialog.setMinimumSize(350, 400)
            
            # 创建主布局
            layout = QVBoxLayout(info_dialog)
            
            # 创建滚动区域
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            
            # 创建内容容器
            content_widget = QWidget()
            content_layout = QVBoxLayout(content_widget)
            
            # 添加图标和标题
            title_layout = QHBoxLayout()
            icon_label = QLabel()
            icon_pixmap = QPixmap("icons/info.png")
            if not icon_pixmap.isNull():
                icon_label.setPixmap(icon_pixmap.scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            title_label = QLabel(info["title"])
            title_label.setStyleSheet("""
                QLabel {
                    color: #2E7D32;
                    font-size: 16px;
                    font-weight: bold;
                }
            """)
            title_layout.addWidget(icon_label)
            title_layout.addWidget(title_label)
            title_layout.addStretch()
            content_layout.addLayout(title_layout)
            
            # 添加分隔线
            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setStyleSheet("background-color: #8AEBC7;")
            content_layout.addWidget(line)
            
            # 添加内容文本
            text_label = QLabel(info["content"])
            text_label.setWordWrap(True)
            text_label.setStyleSheet("""
                QLabel {
                    color: #2E7D32;
                    font-size: 14px;
                    line-height: 1.5;
                    padding: 10px;
                }
            """)
            content_layout.addWidget(text_label)
            content_layout.addStretch()
            
            # 设置滚动区域的内容
            scroll.setWidget(content_widget)
            
            # 设置滚动条样式
            scroll.setStyleSheet("""
                QScrollArea {
                    border: none;
                    background-color: white;
                }
                QScrollBar:vertical {
                    border: none;
                    background: #f0f0f0;
                    width: 8px;
                    margin: 0px;
                }
                QScrollBar::handle:vertical {
                    background: #8AEBC7;
                    min-height: 20px;
                    border-radius: 4px;
                }
                QScrollBar::add-line:vertical {
                    height: 0px;
                }
                QScrollBar::sub-line:vertical {
                    height: 0px;
                }
                QScrollBar:horizontal {
                    border: none;
                    background: #f0f0f0;
                    height: 8px;
                    margin: 0px;
                }
                QScrollBar::handle:horizontal {
                    background: #8AEBC7;
                    min-width: 20px;
                    border-radius: 4px;
                }
                QScrollBar::add-line:horizontal {
                    width: 0px;
                }
                QScrollBar::sub-line:horizontal {
                    width: 0px;
                }
            """)
            
            # 添加滚动区域到主布局
            layout.addWidget(scroll)
            
            # 添加确定按钮
            button_box = QHBoxLayout()
            ok_button = QPushButton("确定")
            ok_button.setStyleSheet("""
                QPushButton {
                    background-color: #8AEBC7;
                    border: none;
                    border-radius: 5px;
                    padding: 8px 16px;
                    color: white;
                    font-weight: bold;
                    min-width: 80px;
                }
                QPushButton:hover {
                    background-color: #4CAF50;
                }
            """)
            ok_button.clicked.connect(info_dialog.accept)
            button_box.addStretch()
            button_box.addWidget(ok_button)
            layout.addLayout(button_box)
            
            # 设置对话框样式
            info_dialog.setStyleSheet("""
                QDialog {
                    background-color: white;
                }
            """)
            
            info_dialog.exec()

class SplitterHandle(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(3)
        self.setCursor(Qt.CursorShape.SizeVerCursor)
        self.setStyleSheet("""
            QWidget {
                background-color: #8AEBC7;
                border-radius: 1px;
            }
        """)
        self.dragging = False
        self.start_y = 0
        self.start_height = 0

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.start_y = event.globalPosition().y()
            self.start_height = self.parent().preview_container.height()

    def mouseMoveEvent(self, event):
        if self.dragging:
            delta = event.globalPosition().y() - self.start_y
            new_height = max(400, min(800, self.start_height - delta))
            self.parent().preview_container.setFixedHeight(int(new_height))

    def mouseReleaseEvent(self, event):
        self.dragging = False

class YOLOv5App(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YOLOv5 垃圾分类检测系统")
        self.setGeometry(100, 100, 1500, 900)
        self.setMinimumSize(800, 600)
        
        # 初始化变量
        self.init_variables()
        
        # 创建主布局
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setSpacing(20)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建背景
        self.background = AnimatedGradientBackground(self)
        self.background.setGeometry(self.rect())
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # 初始化界面
        self.init_ui()
        
        # 设置连接
        self.setup_connections()
        
        # 初始化置信度
        if hasattr(self, 'detection_panel'):
            self.update_confidence(self.detection_panel.conf_spinbox.value())

    def init_ui(self):
        try:
            # 左侧面板
            left_container = QWidget()
            left_container.setMinimumWidth(250)
            left_container.setMaximumWidth(350)
            left_container.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
            
            left_layout = QVBoxLayout(left_container)
            left_layout.setSpacing(10)
            left_layout.setContentsMargins(0, 0, 0, 0)
            
            # 检测控制面板
            self.detection_panel = DetectionPanel()
            left_layout.addWidget(self.detection_panel)
            
            # 按钮区域
            buttons_container = QWidget()
            buttons_layout = QVBoxLayout(buttons_container)
            buttons_layout.setSpacing(10)
            
            self.load_button = ModernButton("加载文件", "icons/upload.png")
            self.detect_button = ModernButton("开始检测", "icons/play.png")
            self.stop_button = ModernButton("停止检测", "icons/stop.png")
            self.save_button = ModernButton("保存结果", "icons/save.png")
            
            for button in [self.load_button, self.detect_button, self.stop_button, self.save_button]:
                buttons_layout.addWidget(button)
            
            left_layout.addWidget(buttons_container)
            
            # RTSP区域
            self.rtsp_container = QFrame()
            self.rtsp_container.setStyleSheet("""
                QFrame {
                    background-color: rgba(255, 255, 255, 220);
                    border-radius: 15px;
                    padding: 10px;
                }
            """)
            rtsp_layout = QHBoxLayout(self.rtsp_container)
            
            rtsp_icon = QLabel()
            rtsp_icon.setPixmap(QIcon("icons/camera.png").pixmap(24, 24))
            self.rtsp_input = QLineEdit()
            self.rtsp_input.setStyleSheet("""
                QLineEdit {
                    background-color: transparent;
                    border: none;
                    color: #2E7D32;
                    font-size: 16px;
                    padding: 5px;
                }
            """)
            self.rtsp_input.setPlaceholderText("输入RTSP地址")
            self.rtsp_input.setVisible(False)
            
            rtsp_layout.addWidget(rtsp_icon)
            rtsp_layout.addWidget(self.rtsp_input)
            left_layout.addWidget(self.rtsp_container)
            self.rtsp_container.setVisible(False)
            
            # 结果面板
            self.result_panel = ResultPanel()
            left_layout.addWidget(self.result_panel)
            
            # 中间预览区域
            middle_container = QWidget()
            middle_container.setMinimumWidth(400)
            middle_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            
            middle_layout = QVBoxLayout(middle_container)
            middle_layout.setSpacing(15)
            middle_layout.setContentsMargins(0, 0, 0, 0)
            
            # 预览容器
            self.preview_container = QFrame()
            self.preview_container.setStyleSheet("""
                QFrame {
                    background-color: rgba(255, 255, 255, 240);
                    border-radius: 20px;
                    padding: 20px;
                }
            """)
            
            preview_layout = QVBoxLayout(self.preview_container)
            preview_layout.setSpacing(15)
            preview_layout.setContentsMargins(20, 20, 20, 20)
            
            # 预览标题
            title_container = QWidget()
            title_layout = QHBoxLayout(title_container)
            title_layout.setContentsMargins(0, 0, 0, 0)
            
            preview_icon = QLabel()
            preview_icon.setPixmap(QIcon("icons/preview.png").pixmap(24, 24))
            preview_title = QLabel("检测预览")
            preview_title.setStyleSheet("color: #2E7D32; font-size: 18px; font-weight: bold;")
            
            title_layout.addWidget(preview_icon)
            title_layout.addWidget(preview_title)
            title_layout.addStretch()
            
            preview_layout.addWidget(title_container)
            
            # 图像显示区域
            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            
            # 创建一个容器来包装图像标签
            image_container = QWidget()
            image_container_layout = QVBoxLayout(image_container)
            image_container_layout.setContentsMargins(0, 0, 0, 0)
            
            self.image_label = QLabel()
            self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.image_label.setMinimumSize(640, 480)
            self.image_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self.image_label.setStyleSheet("""
                QLabel {
                    background-color: rgba(255, 255, 255, 240);
                    border: 2px solid #8AEBC7;
                    border-radius: 20px;
                    padding: 10px;
                }
            """)
            
            image_container_layout.addWidget(self.image_label)
            scroll_area.setWidget(image_container)
            
            # 设置滚动区域的样式
            scroll_area.setStyleSheet("""
                QScrollArea {
                    background: transparent;
                    border: none;
                }
                QScrollBar:vertical {
                    border: none;
                    background: #f0f0f0;
                    width: 10px;
                    margin: 0px;
                }
                QScrollBar::handle:vertical {
                    background: #8AEBC7;
                    min-height: 20px;
                    border-radius: 5px;
                }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                    height: 0px;
                }
                QScrollBar:horizontal {
                    border: none;
                    background: #f0f0f0;
                    height: 10px;
                    margin: 0px;
                }
                QScrollBar::handle:horizontal {
                    background: #8AEBC7;
                    min-width: 20px;
                    border-radius: 5px;
                }
                QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                    width: 0px;
                }
            """)
            
            preview_layout.addWidget(scroll_area)
            
            middle_layout.addWidget(self.preview_container)
            
            # 右侧分类区域
            right_container = QWidget()
            right_container.setMinimumWidth(300)
            right_container.setMaximumWidth(500)
            right_container.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
            
            right_layout = QVBoxLayout(right_container)
            right_layout.setContentsMargins(0, 0, 0, 0)
            
            self.category_display = CategoryDisplay()
            right_layout.addWidget(self.category_display)
            
            # 添加到主布局
            self.main_layout.addWidget(left_container, 2)
            self.main_layout.addWidget(middle_container, 5)
            self.main_layout.addWidget(right_container, 3)
            
        except Exception as e:
            print(f"初始化UI时出错: {str(e)}")
            raise

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'background'):
            self.background.setGeometry(self.rect())
        if hasattr(self, 'current_frame') and self.current_frame is not None:
            self.display_image(self.current_frame)

    def init_variables(self):
        model_path = os.environ.get("GARBAGE_MODEL_PATH", "runs/train/exp10/weights/best.pt")
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model weights not found: {model_path}. "
                "Set GARBAGE_MODEL_PATH or place best.pt at runs/train/exp10/weights/best.pt."
            )
        self.model = torch.hub.load('ultralytics/yolov5', 'custom', path=model_path)
        self.model.conf = 0.40  # 初始置信度
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.source_path = None
        self.save_directory = "output_videos"
        self.detection_results = {}
        self.current_detections = set()

    def setup_connections(self):
        self.load_button.clicked.connect(self.load_source)
        self.detect_button.clicked.connect(self.start_detection)
        self.stop_button.clicked.connect(self.stop_detection)
        self.save_button.clicked.connect(self.save_results)
        self.detection_panel.mode_combo.currentTextChanged.connect(self.on_mode_changed)
        
        # 修改置信度更新连接
        self.detection_panel.conf_spinbox.valueChanged.connect(self.update_confidence)

    def update_confidence(self, value):
        """更新置信度阈值"""
        try:
            # 更新模型置信度
            conf_value = value / 100.0
            self.model.conf = conf_value
            
            # 如果有当前图像，重新进行检测
            if hasattr(self, 'current_frame') and self.current_frame is not None:
                # 转换图像格式
                if len(self.current_frame.shape) == 3:
                    image_rgb = self.current_frame
                else:
                    image_rgb = cv2.cvtColor(self.current_frame, cv2.COLOR_BGR2RGB)
                
                # 重新执行检测
                results = self.model(image_rgb)
                
                # 更新检测结果
                self.update_detection_results(results)
                
                # 显示结果图像
                result_image = results.render()[0]
                self.display_image(result_image)
            
            # 更新UI状态
            self.detection_panel.progress_bar.setValue(value)
            self.detection_panel.status_indicator.setStatus("active")
            
            print(f"置信度已更新为: {conf_value:.2f}")  # 调试信息
            
        except Exception as e:
            print(f"更新置信度时出错: {str(e)}")

    def on_mode_changed(self, mode):
        self.rtsp_container.setVisible(mode == "实时检测")
        self.stop_detection()
        self.detection_panel.status_indicator.setStatus("inactive")

    def load_source(self):
        mode = self.detection_panel.mode_combo.currentText()
        self.current_detections.clear()
        
        try:
            if mode == "图片检测":
                file_filter = "图片文件 (*.jpg *.jpeg *.png *.bmp);;所有文件 (*.*)"
                self.source_path, _ = QFileDialog.getOpenFileName(
                    self,
                    "选择图片文件",
                    "",
                    file_filter
                )
                if self.source_path:
                    # 使用 PIL 读取图片，这样可以处理中文路径
                    image = Image.open(self.source_path)
                    # 转换为 RGB 模式（如果是 RGBA，去掉 alpha 通道）
                    if image.mode == 'RGBA':
                        image = image.convert('RGB')
                    # 转换为 numpy 数组
                    image = np.array(image)
                    # 如果需要，转换颜色空间
                    if len(image.shape) == 2:  # 如果是灰度图
                        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                    elif image.shape[2] == 4:  # 如果是 RGBA
                        image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
                    
                    self.current_frame = image
                    self.display_image(image)
                    self.detection_panel.status_indicator.setStatus("active")
                    print(f"成功加载图片: {self.source_path}")
                
            elif mode == "视频检测":
                file_filter = "视频文件 (*.mp4 *.avi *.mov *.mkv);;所有文件 (*.*)"
                self.source_path, _ = QFileDialog.getOpenFileName(
                    self,
                    "选择视频文件",
                    "",
                    file_filter
                )
                if self.source_path:
                    # 确保视频文件可以打开
                    self.cap = cv2.VideoCapture(self.source_path)
                    if not self.cap.isOpened():
                        raise Exception("无法打开视频文件")
                    
                    # 读取第一帧
                    ret, frame = self.cap.read()
                    if not ret:
                        raise Exception("无法读取视频帧")
                    
                    # 显示第一帧
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    self.current_frame = frame_rgb
                    self.display_image(frame_rgb)
                    self.detection_panel.status_indicator.setStatus("active")
                    print(f"成功加载视频: {self.source_path}")
                    
                    # 释放视频对象，等待开始检测时再重新打开
                    self.cap.release()
                    self.cap = None
        
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载文件时出错：{str(e)}")
            self.source_path = None
            self.detection_panel.status_indicator.setStatus("error")
            print(f"加载文件出错: {str(e)}")

    def start_video_detection(self):
        if not os.path.exists(self.save_directory):
            os.makedirs(self.save_directory)

        try:
            # 重新打开视频文件
            self.cap = cv2.VideoCapture(self.source_path)
            if not self.cap.isOpened():
                raise Exception("无法打开视频文件")

            # 获取视频属性
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            # 设置输出文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.output_path = os.path.join(self.save_directory, f'output_{timestamp}.mp4')
            
            # 创建视频写入器
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(
                self.output_path,
                fourcc,
                fps,
                (width, height)
            )

            if not self.video_writer.isOpened():
                raise Exception("无法创建输出视频文件")

            self.timer.start(30)
            self.stop_button.setEnabled(True)
            self.detect_button.setEnabled(False)
            print("开始视频检测")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动视频检测时出错：{str(e)}")
            self.stop_detection()
            print(f"视频检测出错: {str(e)}")

    def detect_image(self):
        if not self.source_path:
            QMessageBox.warning(self, "警告", "请先加载图片文件！")
            return

        try:
            if self.current_frame is None:
                raise Exception("图像数据无效")
            
            # 执行 YOLO 检测
            results = self.model(self.current_frame)
            
            # 更新检测结果
            self.update_detection_results(results)
            
            # 显示结果图像
            result_image = results.render()[0]
            self.display_image(result_image)
            
            # 分析结果并生成报告
            success = self.analyze_with_deepseek(self.current_frame)
            if success:
                # 更新类别显示的报告内容
                if hasattr(self, 'category_display'):
                    self.category_display.deepseek_analysis = self.deepseek_analysis
            else:
                print("分析失败，无法生成报告")
            
            # 更新进度条
            self.detection_panel.progress_bar.setValue(100)
            print("图片检测完成")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"检测过程出错：{str(e)}")
            print(f"检测过程出错: {str(e)}")

    def start_rtsp_detection(self):
        rtsp_url = self.rtsp_input.text()
        if not rtsp_url:
            QMessageBox.warning(self, "警告", "请输入RTSP地址！")
            return

        if not os.path.exists(self.save_directory):
            os.makedirs(self.save_directory)

        self.cap = cv2.VideoCapture(rtsp_url)
        if not self.cap.isOpened():
            QMessageBox.critical(self, "错误", "无法连接到RTSP流！")
            return

        # 设置视频写入器
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_path = os.path.join(self.save_directory, f'rtsp_{timestamp}.mp4')
        self.video_writer = cv2.VideoWriter(
            self.output_path,
            cv2.VideoWriter_fourcc(*'mp4v'),
            30,
            (width, height)
        )

        self.timer.start(30)
        self.stop_button.setEnabled(True)
        self.detect_button.setEnabled(False)

    def update_frame(self):
        """更新视频帧并进行检测"""
        if self.cap is None or not self.cap.isOpened():
            self.stop_detection()
            return

        try:
            ret, frame = self.cap.read()
            if not ret:
                self.stop_detection()
                return

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.model(frame_rgb)
            
            # 更新检测结果
            self.update_detection_results(results)
            
            # 分析结果并更新报告
            self.analyze_with_deepseek(frame_rgb)
            
            # 渲染结果并保存
            result_frame = results.render()[0]
            if self.video_writer is not None:
                result_frame_bgr = cv2.cvtColor(result_frame, cv2.COLOR_RGB2BGR)
                self.video_writer.write(result_frame_bgr)
            
            self.display_image(result_frame)
            
        except Exception as e:
            print(f"更新视频帧时出错: {str(e)}")
            self.stop_detection()

    def update_detection_results(self, results):
        """更新检测结果显示"""
        result_text = "检测结果\n" + "="*40 + "\n\n"
        stats_text = "统计信息\n" + "="*40 + "\n\n"
        
        try:
            # 获取检测结果
            detections = results.xyxy[0]
            
            # 按类别统计结果
            class_stats = {}
            for det in detections:
                class_id = int(det[5])
                confidence = float(det[4])
                class_name = self.model.names[class_id]
                
                if class_name not in class_stats:
                    class_stats[class_name] = {
                        'count': 1,
                        'confidences': [confidence]
                    }
                else:
                    class_stats[class_name]['count'] += 1
                    class_stats[class_name]['confidences'].append(confidence)
            
            # 更新当前检测结果
            self.current_detections = set(class_stats.keys())
            
            # 格式化检测结果
            for class_name, stats in class_stats.items():
                avg_conf = sum(stats['confidences']) / len(stats['confidences'])
                max_conf = max(stats['confidences'])
                min_conf = min(stats['confidences'])
                
                result_text += f"【{class_name}】\n"
                result_text += f"├─ 数量: {stats['count']}\n"
                result_text += f"├─ 平均置信度: {avg_conf:.1%}\n"
                result_text += f"├─ 最高置信度: {max_conf:.1%}\n"
                result_text += f"└─ 最低置信度: {min_conf:.1%}\n\n"
                
                # 更新累计统计
                if class_name not in self.detection_results:
                    self.detection_results[class_name] = {
                        'total_count': stats['count'],
                        'confidences': stats['confidences']
                    }
                else:
                    self.detection_results[class_name]['total_count'] += stats['count']
                    self.detection_results[class_name]['confidences'].extend(stats['confidences'])
            
            # 格式化统计信息
            for class_name, data in self.detection_results.items():
                avg_conf = sum(data['confidences']) / len(data['confidences'])
                max_conf = max(data['confidences'])
                min_conf = min(data['confidences'])
                
                stats_text += f"【{class_name}】\n"
                stats_text += f"├─ 累计检测数量: {data['total_count']}\n"
                stats_text += f"├─ 平均置信度: {avg_conf:.1%}\n"
                stats_text += f"├─ 历史最高置信度: {max_conf:.1%}\n"
                stats_text += f"└─ 历史最低置信度: {min_conf:.1%}\n\n"
            
            if not class_stats:
                result_text += "未检测到任何物体\n"
                stats_text += "暂无统计数据\n"

        except Exception as e:
            result_text += f"检测过程出现错误：{str(e)}\n"
            stats_text += "暂无统计信息\n"

        # 更新结果面板
        if hasattr(self, 'result_panel'):
            self.result_panel.results_text.setText(result_text)
            self.result_panel.stats_text.setText(stats_text)
        
        # 更新进度条
        if hasattr(self, 'detection_panel'):
            self.detection_panel.progress_bar.setValue(100)

    def display_image(self, image):
        """显示图像"""
        if image is None:
            print("无法显示图像：图像数据为空")
            return
            
        try:
            height, width, channel = image.shape
            bytes_per_line = 3 * width
            
            # 确保图像是RGB格式
            if len(image.shape) == 2:  # 灰度图
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            elif image.shape[2] == 4:  # RGBA图
                image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
            q_image = QImage(image.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)
            
            # 获取可用空间
            available_width = self.image_label.width() - 24  # 减去padding和border
            available_height = self.image_label.height() - 24
            
            # 计算缩放比例
            width_ratio = available_width / width
            height_ratio = available_height / height
            scale_ratio = min(width_ratio, height_ratio)
            
            # 计算目标尺寸
            target_width = int(width * scale_ratio)
            target_height = int(height * scale_ratio)
            
            # 缩放图像
            scaled_pixmap = pixmap.scaled(
                target_width,
                target_height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            
            self.image_label.setPixmap(scaled_pixmap)
            print(f"图像显示成功，尺寸: {target_width}x{target_height}")
            
        except Exception as e:
            print(f"显示图像时出错: {str(e)}")
            
    def eventFilter(self, obj, event):
        """事件过滤器"""
        try:
            if isinstance(obj, QScrollArea) and event.type() == event.Type.Wheel:
                # 确保滚动事件只在滚动区域内有效
                return False
            return super().eventFilter(obj, event)
        except Exception as e:
            print(f"事件过滤器出错: {str(e)}")
            return False

    def stop_detection(self):
        self.timer.stop()
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if hasattr(self, 'video_writer') and self.video_writer is not None:
            self.video_writer.release()
            self.video_writer = None
        
        self.stop_button.setEnabled(False)
        self.detect_button.setEnabled(True)
        self.detection_panel.status_indicator.setStatus("inactive")
        self.detection_panel.progress_bar.setValue(0)

    def save_results(self):
        if not self.current_detections:
            QMessageBox.warning(self, "警告", "没有可保存的检测结果！")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存检测结果",
            os.path.join(self.save_directory, f"detection_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"),
            "文本文件 (*.txt)"
        )
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("检测结果报告\n")
                f.write("=" * 50 + "\n\n")
                f.write(self.result_panel.results_text.toPlainText())
                f.write("\n" + "=" * 50 + "\n\n")
                f.write(self.result_panel.stats_text.toPlainText())
            
            QMessageBox.information(self, "成功", "检测结果已保存！")

    def closeEvent(self, event):
        self.stop_detection()
        event.accept()

    def analyze_with_deepseek(self, image):
        """使用本地模型分析图片并更新报告数据"""
        try:
            # 类别映射字典
            category_mapping = {
                'plastic': '塑料',
                'green-glass': '玻璃',
                'brown-glass': '玻璃',
                'white-glass': '玻璃',
                'metal': '金属',
                'paper': '纸张',
                'battery': '电池',
                'biological': '生物制品',
                'cardboard': '纸板',
                'clothes': '衣物',
                'shoes': '鞋子',
                'trash': '其他垃圾'
            }

            # 使用 YOLO 模型进行检测
            results = self.model(image)
            
            # 分析检测结果
            detections = results.xyxy[0]
            categories = {}
            
            print("\n--- Detection Analysis Start ---")
            if len(detections) == 0:
                print("No objects detected.")
                # Clear previous analysis if nothing is detected
                self.deepseek_analysis = {'report': None, 'suggestion': None, 'classification': None}
                if hasattr(self, 'category_display'):
                    self.category_display.deepseek_analysis = self.deepseek_analysis.copy()
                return False

            # 统计各类别的数量和置信度
            for det in detections:
                class_id = int(det[5])
                confidence = float(det[4])
                detected_class = self.model.names[class_id]
                print(f"Detected: {detected_class} (Confidence: {confidence:.2f})")
                
                # 将英文类别映射为中文类别
                chinese_class = category_mapping.get(detected_class, '其他垃圾')
                print(f"Mapped to: {chinese_class}")

                if chinese_class not in categories:
                    categories[chinese_class] = {
                        'count': 1,
                        'confidence': [confidence],
                        'english_names': {detected_class} # Use a set for unique names
                    }
                else:
                    categories[chinese_class]['count'] += 1
                    categories[chinese_class]['confidence'].append(confidence)
                    categories[chinese_class]['english_names'].add(detected_class)
            
            print(f"Categorized counts: { {k: v['count'] for k, v in categories.items()} }")

            # 找出主要类别（优先数量最多，其次平均置信度最高）
            main_category = None
            max_count = -1
            max_avg_confidence = -1.0
            main_confidence_display = 0.0 # For display in report

            for category, data in categories.items():
                current_count = data['count']
                current_avg_confidence = sum(data['confidence']) / current_count
                
                if current_count > max_count:
                    max_count = current_count
                    max_avg_confidence = current_avg_confidence
                    main_category = category
                    main_confidence_display = max(data['confidence']) # Use highest confidence for display
                elif current_count == max_count and current_avg_confidence > max_avg_confidence:
                    # Tie-breaker: higher average confidence wins
                    max_avg_confidence = current_avg_confidence
                    main_category = category
                    main_confidence_display = max(data['confidence'])
            
            print(f"Determined Main Category: {main_category}")

            if main_category:
                # 生成分析结果
                analysis = {
                    'classification': {
                        'category': main_category,
                        'confidence': main_confidence_display, # Use highest confidence for display
                        'subcategories': [f"{cat}({', '.join(sorted(list(data['english_names'])))})" 
                                        for cat, data in categories.items()]
                    },
                    'environmental_impact': self.get_environmental_impact(main_category),
                    'recommendations': self.get_recommendations(main_category)
                }
                
                # 更新报告和建议数据
                self.deepseek_analysis = {
                    'report': self.generate_report(analysis),
                    'suggestion': self.generate_suggestion(analysis),
                    'classification': analysis['classification']
                }
                print("Analysis data updated successfully.")
                
                # 确保报告内容被传递到类别显示组件
                if hasattr(self, 'category_display'):
                    self.category_display.deepseek_analysis = self.deepseek_analysis.copy()
                    print("Category display updated.")
                
                print("--- Detection Analysis End ---")
                return True
            else:
                print("Could not determine main category.")
                # Clear analysis if no main category found
                self.deepseek_analysis = {'report': None, 'suggestion': None, 'classification': None}
                if hasattr(self, 'category_display'):
                    self.category_display.deepseek_analysis = self.deepseek_analysis.copy()
                print("--- Detection Analysis End (No Main Category) ---")
                return False

        except Exception as e:
            print(f"分析过程出错: {str(e)}")
            # Clear analysis on error
            self.deepseek_analysis = {'report': None, 'suggestion': None, 'classification': None}
            if hasattr(self, 'category_display'):
                self.category_display.deepseek_analysis = self.deepseek_analysis.copy()
            print(f"--- Detection Analysis End (Error: {e}) ---")
            return False

    def get_environmental_impact(self, category):
        """获取环境影响信息"""
        impact_data = {
            "塑料": {
                "degradation_time": "约500年",
                "pollution_level": "高",
                "recycling_value": "中等",
                "water_pollution": "严重",
                "soil_pollution": "严重",
                "air_pollution": "中等",
                "marine_impact": "极高",
                "wildlife_impact": "严重",
                "energy_consumption": "高",
                "detailed_effects": [
                    "微塑料污染水源和土壤",
                    "对海洋生物造成致命威胁",
                    "分解过程释放有害物质",
                    "影响食物链和生态系统",
                    "回收过程能耗较高"
                ]
            },
            "纸张": {
                "degradation_time": "2-6个月",
                "pollution_level": "低",
                "recycling_value": "高",
                "water_pollution": "低",
                "soil_pollution": "低",
                "air_pollution": "低",
                "marine_impact": "低",
                "wildlife_impact": "低",
                "energy_consumption": "中等",
                "detailed_effects": [
                    "可生物降解",
                    "回收过程相对环保",
                    "生产过程耗水量大",
                    "可能导致森林资源消耗",
                    "回收再利用效率高"
                ]
            },
            "纸板": {
                "degradation_time": "2-5个月",
                "pollution_level": "低",
                "recycling_value": "高",
                "water_pollution": "低",
                "soil_pollution": "低",
                "air_pollution": "低",
                "marine_impact": "低",
                "wildlife_impact": "低",
                "energy_consumption": "中等",
                "detailed_effects": [
                    "易于生物降解",
                    "回收工艺成熟",
                    "生产需要大量木材",
                    "可完全循环利用",
                    "运输成本较高"
                ]
            },
            "金属": {
                "degradation_time": "50-100年",
                "pollution_level": "中等",
                "recycling_value": "高",
                "water_pollution": "中等",
                "soil_pollution": "高",
                "air_pollution": "中等",
                "marine_impact": "中等",
                "wildlife_impact": "中等",
                "energy_consumption": "高",
                "detailed_effects": [
                    "氧化过程可能污染土壤",
                    "回收过程节能显著",
                    "开采过程环境影响大",
                    "可无限次回收利用",
                    "废弃物处理难度大"
                ]
            },
            "玻璃": {
                "degradation_time": "数百万年",
                "pollution_level": "低",
                "recycling_value": "高",
                "water_pollution": "低",
                "soil_pollution": "低",
                "air_pollution": "低",
                "marine_impact": "中等",
                "wildlife_impact": "中等",
                "energy_consumption": "中等",
                "detailed_effects": [
                    "可完全回收再利用",
                    "破碎后对生物有危害",
                    "生产能耗相对较高",
                    "回收过程环保高效",
                    "储存运输易破损"
                ]
            },
            "电池": {
                "degradation_time": "数百年",
                "pollution_level": "极高",
                "recycling_value": "高",
                "water_pollution": "极高",
                "soil_pollution": "极高",
                "air_pollution": "高",
                "marine_impact": "极高",
                "wildlife_impact": "极高",
                "energy_consumption": "高",
                "detailed_effects": [
                    "重金属污染严重",
                    "对地下水造成污染",
                    "燃烧会释放有毒气体",
                    "对生态系统危害大",
                    "需专业回收处理"
                ]
            },
            "生物制品": {
                "degradation_time": "1-12个月",
                "pollution_level": "中等",
                "recycling_value": "中等",
                "water_pollution": "中等",
                "soil_pollution": "低",
                "air_pollution": "低",
                "marine_impact": "低",
                "wildlife_impact": "低",
                "energy_consumption": "低",
                "detailed_effects": [
                    "可自然降解",
                    "可能含有有害物质",
                    "需要专业处理",
                    "易产生异味",
                    "可制作有机肥料"
                ]
            },
            "衣物": {
                "degradation_time": "数月至数年",
                "pollution_level": "中等",
                "recycling_value": "高",
                "water_pollution": "中等",
                "soil_pollution": "低",
                "air_pollution": "低",
                "marine_impact": "中等",
                "wildlife_impact": "低",
                "energy_consumption": "中等",
                "detailed_effects": [
                    "合成纤维难降解",
                    "可循环再利用",
                    "清洗过程耗水大",
                    "染料可能污染水源",
                    "适合二次利用"
                ]
            },
            "鞋子": {
                "degradation_time": "25-40年",
                "pollution_level": "中等",
                "recycling_value": "低",
                "water_pollution": "低",
                "soil_pollution": "中等",
                "air_pollution": "低",
                "marine_impact": "中等",
                "wildlife_impact": "低",
                "energy_consumption": "中等",
                "detailed_effects": [
                    "复合材料难降解",
                    "回收分类困难",
                    "部分材料可再利用",
                    "填埋占用空间大",
                    "建议捐赠再利用"
                ]
            },
            "其他垃圾": {
                "degradation_time": "不确定",
                "pollution_level": "中等",
                "recycling_value": "低",
                "water_pollution": "中等",
                "soil_pollution": "中等",
                "air_pollution": "中等",
                "marine_impact": "中等",
                "wildlife_impact": "中等",
                "energy_consumption": "中等",
                "detailed_effects": [
                    "成分复杂难分类",
                    "回收价值较低",
                    "处理方式多样",
                    "建议源头减量",
                    "需要分类处理"
                ]
            }
        }
        
        # 如果找不到对应类别的信息，返回默认值
        default_impact = {
            "degradation_time": "未知",
            "pollution_level": "未知",
            "recycling_value": "未知",
            "water_pollution": "未知",
            "soil_pollution": "未知",
            "air_pollution": "未知",
            "marine_impact": "未知",
            "wildlife_impact": "未知",
            "energy_consumption": "未知",
            "detailed_effects": [
                "建议按照当地垃圾分类指引处理",
                "注意安全环保",
                "遵循回收规范",
                "合理分类投放",
                "关注环境保护"
            ]
        }
        
        return impact_data.get(category, default_impact)

    def get_recommendations(self, category):
        """获取处理建议"""
        recommendations = {
            "塑料": {
                "disposal": [
                    "清洗干净后分类投放",
                    "压扁以节省空间",
                    "去除瓶盖等其他材质",
                    "投放到专门的塑料回收箱"
                ],
                "alternatives": [
                    "使用可重复使用的布袋",
                    "选择可降解材料制品",
                    "使用玻璃或不锈钢容器",
                    "自带购物袋和水杯"
                ],
                "reduction": [
                    "减少使用一次性塑料制品",
                    "选择简单包装的商品",
                    "循环使用塑料容器",
                    "支持无塑包装"
                ]
            },
            "玻璃": {
                "disposal": [
                    "轻拿轻放避免破碎",
                    "单独包装碎玻璃",
                    "按颜色分类回收",
                    "投放到专门的玻璃回收箱"
                ],
                "alternatives": [
                    "选择耐用玻璃制品",
                    "使用不易碎材质",
                    "购买可重复使用的容器",
                    "选择环保包装"
                ],
                "reduction": [
                    "妥善保管避免破损",
                    "循环使用玻璃容器",
                    "选择适量包装",
                    "支持玻璃制品回收"
                ]
            },
            "金属": {
                "disposal": [
                    "清洗干净后回收",
                    "压扁以节省空间",
                    "分类投放到金属回收箱",
                    "大型金属物品送专门回收点"
                ],
                "alternatives": [
                    "选择可重复使用的产品",
                    "使用环保材质替代",
                    "购买耐用金属制品",
                    "支持再生金属制品"
                ],
                "reduction": [
                    "延长使用寿命",
                    "及时维修保养",
                    "避免过度包装",
                    "支持金属回收再利用"
                ]
            },
            "纸张": {
                "disposal": [
                    "保持干燥",
                    "去除不可回收物",
                    "分类堆放",
                    "投放到纸张回收箱"
                ],
                "alternatives": [
                    "使用电子文档",
                    "选择双面打印",
                    "使用再生纸制品",
                    "采用无纸化办公"
                ],
                "reduction": [
                    "避免不必要打印",
                    "重复使用纸张背面",
                    "选择简约包装",
                    "支持纸张回收再利用"
                ]
            },
            "电池": {
                "disposal": [
                    "不可与其他垃圾混放",
                    "送至专门回收点",
                    "使用专门收集容器",
                    "防止挤压和高温"
                ],
                "alternatives": [
                    "使用充电电池",
                    "选择节能产品",
                    "使用太阳能设备",
                    "采用外接电源"
                ],
                "reduction": [
                    "正确使用和保养",
                    "选择耐用电池",
                    "及时充电维护",
                    "避免能源浪费"
                ]
            }
        }
        
        # 如果找不到对应类别的建议，返回通用建议
        default_recommendations = {
            "disposal": [
                "请按照当地垃圾分类指引处理",
                "注意分类投放",
                "保持干净整洁",
                "遵守收运时间"
            ],
            "alternatives": [
                "选择环保替代品",
                "使用可重复使用物品",
                "购买耐用产品",
                "支持绿色产品"
            ],
            "reduction": [
                "适量购买使用",
                "避免过度消费",
                "注意物尽其用",
                "提倡环保理念"
            ]
        }
        
        return recommendations.get(category, default_recommendations)

    def generate_report(self, analysis):
        """根据分析结果生成详细报告"""
        env_impact = analysis['environmental_impact']
        
        # 创建环境影响评级的可视化表示
        def get_impact_visual(level):
            impact_levels = {
                "极高": "■■■■■",
                "高": "■■■■□",
                "中等": "■■■□□",
                "低": "■■□□□",
                "未知": "□□□□□"
            }
            return impact_levels.get(level, "□□□□□")

        return f"""垃圾分类智能分析报告
===========================

1. 物品识别结果
--------------------------
• 主要类别：{analysis['classification']['category']}
• 置信度：{analysis['classification']['confidence']:.1%}
• 子类别：{', '.join(analysis['classification']['subcategories'])}

2. 环境影响评估
--------------------------
• 基本信息：
  - 降解周期：{env_impact['degradation_time']}
  - 回收价值：{env_impact['recycling_value']}

• 污染指数：
  - 综合污染：{env_impact['pollution_level']} {get_impact_visual(env_impact['pollution_level'])}
  - 水体污染：{env_impact['water_pollution']} {get_impact_visual(env_impact['water_pollution'])}
  - 土壤污染：{env_impact['soil_pollution']} {get_impact_visual(env_impact['soil_pollution'])}
  - 空气污染：{env_impact['air_pollution']} {get_impact_visual(env_impact['air_pollution'])}

• 生态影响：
  - 海洋影响：{env_impact['marine_impact']} {get_impact_visual(env_impact['marine_impact'])}
  - 野生生物：{env_impact['wildlife_impact']} {get_impact_visual(env_impact['wildlife_impact'])}
  - 能源消耗：{env_impact['energy_consumption']} {get_impact_visual(env_impact['energy_consumption'])}

• 详细影响：
{chr(10).join(['  - ' + effect for effect in env_impact['detailed_effects']])}

3. 处理建议
--------------------------
• 正确投放方式：
{chr(10).join(['  - ' + x for x in analysis['recommendations']['disposal']])}

4. 替代方案
--------------------------
• 环保替代品：
{chr(10).join(['  - ' + x for x in analysis['recommendations']['alternatives']])}

5. 减量建议
--------------------------
• 源头减量：
{chr(10).join(['  - ' + x for x in analysis['recommendations']['reduction']])}"""

    def generate_suggestion(self, analysis):
        """根据 DeepSeek 分析结果生成建议"""
        return f"""智能垃圾分类建议
===========================

1. 即时处理建议
--------------------------
• 分类要点：
  - 确认物品为{analysis['classification']['category']}类
  - 按照规范进行分类投放
  - 注意清洁和压缩处理

2. 环保提醒
--------------------------
• 环境影响：
  - 降解周期：{analysis['environmental_impact']['degradation_time']}
  - 污染等级：{analysis['environmental_impact']['pollution_level']}
  - 回收价值：{analysis['environmental_impact']['recycling_value']}

3. 正确处置流程
--------------------------
• 处理步骤：
{chr(10).join(['  - ' + x for x in analysis['recommendations']['disposal']])}

4. 未来改进建议
--------------------------
• 替代方案：
{chr(10).join(['  - ' + x for x in analysis['recommendations']['alternatives']])}

5. 减量措施
--------------------------
• 行动建议：
{chr(10).join(['  - ' + x for x in analysis['recommendations']['reduction']])}"""

    def start_detection(self):
        """开始检测过程"""
        if not self.source_path and self.detection_panel.mode_combo.currentText() != "实时检测":
            QMessageBox.warning(self, "警告", "请先加载文件！")
            return

        try:
            mode = self.detection_panel.mode_combo.currentText()
            self.detection_panel.status_indicator.setStatus("active")
            self.detection_panel.progress_bar.setValue(0)

            if mode == "图片检测":
                self.detect_image()
            elif mode == "视频检测":
                self.start_video_detection()
            elif mode == "实时检测":
                self.start_rtsp_detection()
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动检测时出错：{str(e)}")
            self.detection_panel.status_indicator.setStatus("error")
            print(f"启动检测时出错: {str(e)}")

    def wheelEvent(self, event):
        """处理鼠标滚轮事件"""
        try:
            # 获取当前焦点部件
            focused_widget = QApplication.focusWidget()
            if focused_widget and isinstance(focused_widget, QScrollArea):
                # 如果焦点在滚动区域上，让事件继续传递
                event.accept()
            else:
                # 否则忽略事件
                event.ignore()
        except Exception as e:
            print(f"处理滚轮事件时出错: {str(e)}")
            event.ignore()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = YOLOv5App()
    window.show()
    sys.exit(app.exec())
