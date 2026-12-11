# 免责声明：本工具箱仅供个人学习和合法的技术交流使用。请勿用于任何非法、恶意或未经授权的网络攻击活动。任何因使用本工具而产生的直接或间接后果，均由使用者自行承担，开发者概不负责。

"""工具箱 —— 让 Python 写界面变简单的中文工具库。

所有函数和类都用中文命名，条件、颜色、单位也尽量用中文写。
"""

import atexit
import ctypes
import json
import os
import random
import re
import sqlite3
import string
import subprocess
import sys
import threading
import time

# =========================================================
# 打字机系列
# =========================================================

def 打字机(想说的话, 速度=0.05):
    for 字符 in str(想说的话):
        sys.stdout.write(字符)
        sys.stdout.flush()
        time.sleep(速度)
    print()

def 彩色打字机(你想说的话, 颜色="白色", 速度=0.05):
    颜料配方 = {
        "红色": "\033[91m", "绿色": "\033[92m", "蓝色": "\033[94m",
        "白色": "\033[97m", "黄色": "\033[93m"
    }
    换色 = 颜料配方.get(颜色, "\033[0m")
    还原 = "\033[0m"
    sys.stdout.write(换色)
    for 字符 in str(你想说的话):
        sys.stdout.write(字符)
        sys.stdout.flush()
        time.sleep(速度)
    sys.stdout.write(还原)
    print()

def 不换行打印(内容):
    print(内容, end="")

# =========================================================
# 时间与文件
# =========================================================

def 获取当前时间():
    return time.strftime("%H:%M:%S")

def 获取时间戳():
    return time.strftime("%Y-%m-%d_%H-%M-%S")

def 确保存在(路径):
    if not os.path.exists(路径):
        os.makedirs(路径)

def 续写文件(地点, 内容=""):
    文件夹路径 = os.path.dirname(地点)
    if 文件夹路径 and not os.path.exists(文件夹路径):
        os.makedirs(文件夹路径)
    with open(地点, "a", encoding="utf-8") as 笔:
        if 内容:
            笔.write(内容 + "\n")

def 重写文件(地点, 内容=""):
    文件夹路径 = os.path.dirname(地点)
    if 文件夹路径 and not os.path.exists(文件夹路径):
        os.makedirs(文件夹路径)
    with open(地点, "w", encoding="utf-8") as 笔:
        if 内容:
            笔.write(内容 + "\n")

def 查看文件(地点):
    try:
        with open(地点, "r", encoding="utf-8") as 笔:
            return 笔.read()
    except FileNotFoundError:
        return ""

# =========================================================
# 系统交互
# =========================================================

def 清空屏幕():
    subprocess.call('cls' if os.name == 'nt' else 'clear', shell=True)

def 弹出消息(内容, 标题="消息"):
    ctypes.windll.user32.MessageBoxW(0, 内容, 标题, 0)

def 暂停程序(提示="按回车键继续..."):
    input(提示)

def _问一下(标题, 内容):
    """弹一个「是 / 否」对话框，返回 True 或 False。判断弹窗和选择弹窗都走这里。"""
    import tkinter as tk
    from tkinter import messagebox
    根 = tk.Tk()
    根.withdraw()
    根.attributes("-topmost", True)
    try:
        结果 = messagebox.askyesno(标题, 内容, parent=根)
    finally:
        根.destroy()
    return bool(结果)

def 判断弹窗(标题, 内容):
    """弹「是 / 否」，返回 True 或 False。"""
    return _问一下(标题, 内容)

def 选择弹窗(标题="", 内容="", 按钮1="确定", 按钮2="取消"):
    """弹「是 / 否」，点是返回 按钮1，点否返回 按钮2。"""
    return 按钮1 if _问一下(标题, 内容) else 按钮2

# =========================================================
# 随机与数据处理
# =========================================================

def 随机抽一个(列表):
    return random.choice(列表)

def 随机数字(最小值, 最大值):
    return random.randint(最小值, 最大值)

def 对齐小数(数字, 位数=2):
    return round(数字, 位数)

def 打乱列表(原列表):
    新列表 = 原列表[:]
    random.shuffle(新列表)
    return 新列表

# =========================================================
# 进度条
# =========================================================

def 显示进度条(总任务数, 当前进度, 标题="加载中"):
    已完成 = int(当前进度 / 总任务数 * 20)
    未完成 = 20 - 已完成
    进度条 = "█" * 已完成 + "░" * 未完成
    sys.stdout.write(f"\r{标题}: [{进度条}] {int(当前进度/总任务数*100)}%")
    sys.stdout.flush()

# =========================================================
# 统计图表（中文字体修复版 + 界面按钮中文化）
# =========================================================

_图表界面已汉化 = False

def _中文图表界面():
    """把 matplotlib 图形窗口的工具栏和「参数」对话框全部换成中文。

    只在第一次调用时生效，之后再调直接返回。
    不改 matplotlib 安装目录里的文件，只在内存里替换，重装 Python 也不会坏。
    """
    global _图表界面已汉化
    if _图表界面已汉化:
        return
    try:
        from matplotlib.backend_bases import NavigationToolbar2
        from matplotlib.backends import backend_qt as _bq
        from matplotlib.backends.qt_editor import figureoptions as _fo
        from matplotlib.backends.qt_editor import _formlayout as _fl

        # ---- 1. 工具栏按钮（图标不动，名字和悬停提示换中文）----
        中文工具项 = [
            ("主页", "回到最初的视角", "home", "home"),
            ("后退", "回到上一个视角", "back", "back"),
            ("前进", "到下一个视角", "forward", "forward"),
            (None, None, None, None),
            ("平移", "左键拖动画面，右键缩放\nx/y 锁定单个轴，Ctrl 锁定比例", "move", "pan"),
            ("缩放", "框选一块区域放大\nx/y 锁定单个轴", "zoom_to_rect", "zoom"),
            ("子图", "调整子图的位置和间距", "subplots", "configure_subplots"),
            ("参数", "修改坐标轴、曲线和图的样子", "qt4_editor_options", "edit_parameters"),
            (None, None, None, None),
            ("保存", "把这张图存成图片", "filesave", "save_figure"),
        ]
        NavigationToolbar2.toolitems = tuple(中文工具项)
        _bq.NavigationToolbar2QT.toolitems = list(中文工具项)

        # ---- 2. 下拉框里的英文选项 ----
        _fo.LINESTYLES = {
            "-": "实线", "--": "虚线", "-.": "点划线",
            ":": "点线", "None": "无线条",
        }
        _fo.DRAWSTYLES = {
            "default": "默认",
            "steps-pre": "阶梯（前）", "steps": "阶梯（前）",
            "steps-mid": "阶梯（中）", "steps-post": "阶梯（后）",
        }
        _fo.MARKERS = {
            "None": "无标记", "": "无标记", " ": "无标记",
            "o": "圆点", ".": "小点", ",": "像素点", "v": "倒三角",
            "^": "正三角", "<": "左三角", ">": "右三角",
            "1": "下叉", "2": "上叉", "3": "左叉", "4": "右叉",
            "s": "方块", "p": "五边形", "P": "粗十字", "*": "星形",
            "h": "六边形", "H": "六边形2", "+": "十字", "x": "叉号",
            "X": "粗叉号", "d": "细菱形", "D": "菱形",
            "|": "竖线", "_": "横线",
        }

        # ---- 3. 「参数」对话框里的字段名：改源码再重新执行一遍 ----
        import inspect
        import textwrap

        源码 = inspect.getsource(_fo.figure_edit)
        _表 = [
            ('<b>{name.title()}-Axis</b>', '<b>{_轴名(name)}</b>'),
            ("'(Re-)Generate automatic legend'", "'重新生成自动图例'"),
            ("('Title',", "('标题',"),
            ("('Min. value',", "('最小值',"),
            ("('Max. value',", "('最大值',"),
            ("('Min',", "('最小值',"),
            ("('Max',", "('最大值',"),
            ("('Label',", "('名称',"),
            ("('Scale',", "('刻度方式',"),
            ("[axis.get_scale(),", "[_刻度名(axis.get_scale()),"),
            ("'linear', 'log', 'symlog', 'logit'", "'linear（线性）', 'log（对数）', 'symlog（对称对数）', 'logit（逻辑）'"),
            ("'<b>Line</b>'", "'<b>线条</b>'"),
            ("'<b>Marker</b>'", "'<b>标记点</b>'"),
            ("('Line style',", "('线型',"),
            ("('Draw style',", "('绘制方式',"),
            ("('Width',", "('线宽',"),
            ("('Color (RGBA)',", "('颜色',"),
            ("('Style',", "('形状',"),
            ("('Size',", "('大小',"),
            ("('Face color (RGBA)',", "('填充色',"),
            ("('Edge color (RGBA)',", "('边框色',"),
            ("('Colormap',", "('配色方案',"),
            ("'Interpolation stage'", "'插值阶段'"),
            ("'Interpolation'", "'插值方式'"),
            ('"Unexpected field"', '"出现了预料之外的字段"'),
            ('title="Figure options"', 'title="参数设置"'),
        ]
        for 旧, 新 in _表:
            源码 = 源码.replace(旧, 新)

        命名空间 = dict(vars(_fo))
        命名空间["_轴名"] = lambda n: {
            "x": "X 轴（横轴）", "y": "Y 轴（纵轴）", "z": "Z 轴",
        }.get(n, n + " 轴")
        命名空间["_刻度名"] = lambda s: {
            "linear": "linear（线性）", "log": "log（对数）",
            "symlog": "symlog（对称对数）", "logit": "logit（逻辑）",
        }.get(s, s)
        命名空间["chain"] = _fo.chain
        exec(compile(textwrap.dedent(源码), "<中文参数面板>", "exec"), 命名空间)
        _fo.figure_edit = 命名空间["figure_edit"]

        # 工具栏里保存的引用也要换过来（backend_qt 里是模块内引用）
        _bq.figureoptions = _fo

        # ---- 4. 对话框标题和底部按钮 ----
        _原对话框init = _fl.FormDialog.__init__

        def _新对话框init(self, data, title="", comment="", icon=None,
                          parent=None, apply=None):
            _表 = {
                "": "参数设置",
                "Form Dialog": "参数设置",
                "Figure options": "参数设置",
                "Customize": "选择要修改的子图",
            }
            新标题 = _表.get(title, title)
            _原对话框init(self, data, title=新标题, comment=comment,
                          icon=icon, parent=parent, apply=apply)
            对照 = {"OK": "确定", "Ok": "确定", "Apply": "应用",
                    "Cancel": "取消", "&OK": "确定", "&Cancel": "取消",
                    "&Apply": "应用"}
            try:
                for 钮 in self.bbox.buttons():
                    词 = 钮.text().strip()
                    if 词 in 对照:
                        钮.setText(对照[词])
            except Exception:
                pass

        _fl.FormDialog.__init__ = _新对话框init

        # ---- 5. 「子图」对话框（SubplotToolQt）整个换成中文版 ----
        from matplotlib import cbook as _cbook
        from PySide6 import QtWidgets as _QW
        from PySide6 import QtGui as _QG

        _原子图工具 = _bq.SubplotToolQt

        class 中文子图工具(_原子图工具):
            """matplotlib 的 SubplotToolQt，只把界面文字换成中文。"""

            def __init__(self, targetfig, parent):
                _QW.QDialog.__init__(self, parent)
                self.setWindowIcon(_QG.QIcon(
                    str(_cbook._get_data_path("images/matplotlib.png"))))
                self.setObjectName("SubplotTool")
                self.setWindowTitle("子图设置")
                self._spinboxes = {}
                main_layout = _QW.QHBoxLayout()
                self.setLayout(main_layout)
                滑块名 = {"top": "上边距", "bottom": "下边距",
                          "left": "左边距", "right": "右边距",
                          "hspace": "上下间距", "wspace": "左右间距"}
                for group, spinboxes, buttons in [
                        ("边距",
                         ["top", "bottom", "left", "right"],
                         [("导出数值", self._export_values)]),
                        ("间距",
                         ["hspace", "wspace"],
                         [("自动紧凑", self._tight_layout),
                          ("重设为默认", self._reset),
                          ("关闭", self.close)])]:
                    layout = _QW.QVBoxLayout()
                    main_layout.addLayout(layout)
                    box = _QW.QGroupBox(group)
                    layout.addWidget(box)
                    inner = _QW.QFormLayout(box)
                    for name in spinboxes:
                        self._spinboxes[name] = spinbox = _QW.QDoubleSpinBox()
                        spinbox.setRange(0, 1)
                        spinbox.setDecimals(3)
                        spinbox.setSingleStep(0.005)
                        spinbox.setKeyboardTracking(False)
                        spinbox.valueChanged.connect(self._on_value_changed)
                        inner.addRow(滑块名.get(name, name), spinbox)
                    layout.addStretch(1)
                    for name, method in buttons:
                        button = _QW.QPushButton(name)
                        button.setAutoDefault(False)
                        button.clicked.connect(method)
                        layout.addWidget(button)
                        if name == "关闭":
                            button.setFocus()
                self._figure = targetfig
                self._defaults = {}
                self._export_values_dialog = None
                self.update_from_current_subplotpars()

            def _export_values(self):
                self._export_values_dialog = _QW.QDialog(self)
                self._export_values_dialog.setWindowTitle("导出的数值")
                layout = _QW.QVBoxLayout()
                self._export_values_dialog.setLayout(layout)
                text = _QW.QPlainTextEdit()
                text.setReadOnly(True)
                layout.addWidget(text)
                text.setPlainText(
                    ",\n".join(f"{attr}={spinbox.value():.3}"
                               for attr, spinbox in self._spinboxes.items()))
                size = text.maximumSize()
                size.setHeight(
                    _QG.QFontMetrics(text.document().defaultFont())
                    .size(0, text.toPlainText()).height() + 20)
                text.setMaximumSize(size)
                self._export_values_dialog.show()

        _bq.SubplotToolQt = 中文子图工具

        # ---- 6. 「保存」按钮的文件对话框 ----
        import os as _os
        import matplotlib as _mpl

        def _中文save_figure(self, *args):
            filetypes = self.canvas.get_supported_filetypes_grouped()
            sorted_filetypes = sorted(filetypes.items())
            default_filetype = self.canvas.get_default_filetype()

            startpath = _os.path.expanduser(_mpl.rcParams['savefig.directory'])
            start = _os.path.join(startpath, self.canvas.get_default_filename())
            filters = []
            selectedFilter = None
            for name, exts in sorted_filetypes:
                exts_list = " ".join(['*.%s' % ext for ext in exts])
                filter = f'{name} ({exts_list})'
                if default_filetype in exts:
                    selectedFilter = filter
                filters.append(filter)
            filters = ';;'.join(filters)

            fname, filter = _bq.QtWidgets.QFileDialog.getSaveFileName(
                self.canvas.parent(), "把这张图存到哪里", start,
                filters, selectedFilter)
            if fname:
                if startpath != "":
                    _mpl.rcParams['savefig.directory'] = _os.path.dirname(fname)
                try:
                    self.canvas.figure.savefig(fname)
                except Exception as e:
                    _bq.QtWidgets.QMessageBox.critical(
                        self, "保存失败", str(e),
                        _bq.QtWidgets.QMessageBox.StandardButton.Ok,
                        _bq.QtWidgets.QMessageBox.StandardButton.NoButton)
            return fname

        _bq.NavigationToolbar2QT.save_figure = _中文save_figure

        _图表界面已汉化 = True
    except Exception as 出错:
        print(f"⚠️ 图表界面中文化失败（图表本身照样能画）：{出错}")

def _套字体和中文界面():
    """设置中文字体，并把界面汉化一次。"""
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    _中文图表界面()

def 柱状图(项目, 数值, 标题="我的图表"):
    """画一个柱状图。项目填名字列表，数值填数据列表。"""
    import matplotlib.pyplot as plt
    _套字体和中文界面()
    plt.bar(项目, 数值)
    plt.title(标题)
    plt.show()

def 折线图(时间, 数值, 标题="我的曲线"):
    """画一条折线图。时间填X轴数据，数值填Y轴数据。"""
    import matplotlib.pyplot as plt
    _套字体和中文界面()
    plt.plot(时间, 数值)
    plt.title(标题)
    plt.show()

# =========================================================
# 数据库
# =========================================================

class 数据库:
    """一个用中文写条件的小数据库。

    条件里能用的中文符号（会换成对应的英文）：
        大于 >    小于 <    等于 =    不等于 !=
        而且 AND  或者 OR   包含 LIKE
    """

    # 长的放前面，避免「不等于」被「等于」先吃掉
    _符号表 = [
        ("不等于", "!="),
        ("大于等于", ">="),
        ("小于等于", "<="),
        ("大于", ">"),
        ("小于", "<"),
        ("等于", "="),
        ("而且", " AND "),
        ("或者", " OR "),
        ("包含", "LIKE"),
    ]

    @classmethod
    def _翻译条件(cls, 条件):
        """把 '名字 等于 小鼠' 这种条件翻成 SQL。"""
        条件 = 条件.strip()
        for 中文, 英文 in cls._符号表:
            条件 = 条件.replace(中文, 英文)
        # "LIKE 小鼠" 自动补百分号，不然匹配不到任何东西
        return re.sub(r"LIKE\s+([^'\"]\S*)", r"LIKE '%\1%'", 条件)

    def __init__(self, 名字):
        self.连接 = sqlite3.connect(名字)
        self.游标 = self.连接.cursor()

    def 建个表(self, 表, 列):
        """建表，列可以用中文类型：文字、整数、小数"""
        列 = 列.replace("文字", "TEXT")
        列 = 列.replace("整数", "INTEGER")
        列 = 列.replace("小数", "REAL")
        self.游标.execute(f"CREATE TABLE IF NOT EXISTS {表} ({列})")

    def 加一行(self, 表, 值):
        """加一行，值像 ('小鼠', 13)"""
        占位 = ",".join(["?"] * len(值))
        self.游标.execute(f"INSERT INTO {表} VALUES ({占位})", 值)
        self.连接.commit()

    def 查一下(self, 表, 条件=""):
        """查数据，条件支持中文：大于、小于、等于、不等于、而且、或者、包含"""
        if 条件.strip():
            self.游标.execute(f"SELECT * FROM {表} WHERE {self._翻译条件(条件)}")
        else:
            self.游标.execute(f"SELECT * FROM {表}")
        return self.游标.fetchall()

    def 删一行(self, 表, 条件):
        """删数据，条件像 '名字 = 小鼠'"""
        self.游标.execute(f"DELETE FROM {表} WHERE {self._翻译条件(条件)}")
        self.连接.commit()

    def 关掉它(self):
        """关闭数据库"""
        self.连接.close()

# =========================================================
# 画图（turtle）
# =========================================================

class 画图:
    颜色表 = {
        "红色": "red", "绿色": "green", "蓝色": "blue",
        "黄色": "yellow", "橙色": "orange", "紫色": "purple",
        "黑色": "black", "白色": "white", "金色": "gold",
        "粉色": "pink", "青色": "cyan", "灰色": "gray",
    }

    def __init__(self):
        import turtle
        self.t = turtle.Turtle()
        self.t.speed(0)

    def 前进(self, 步):
        self.t.forward(步)

    def 后退(self, 步):
        self.t.backward(步)

    def 左转(self, 角度):
        self.t.left(角度)

    def 右转(self, 角度):
        self.t.right(角度)

    def 抬笔(self):
        self.t.penup()

    def 落笔(self):
        self.t.pendown()

    def 颜色(self, 色):
        if 色 in self.颜色表:
            色 = self.颜色表[色]
        self.t.color(色)

    def 粗细(self, 宽):
        self.t.pensize(宽)

    def 速度(self, 速):
        self.t.speed(速)

    def 画圆(self, 半径):
        self.t.circle(半径)

    def 写(self, 内容, 字号=12):
        self.t.write(内容, font=("微软雅黑", 字号, "normal"))

    def 结束(self):
        import turtle
        turtle.done()

    def 保存(self, 文件名="我的画", 格式=None):
        """保存画面。

        格式：png / ps 两种。不填就自动看文件名后缀：
            保存("我的画.png")  → PNG（能直接双击打开）
            保存("我的画")       → PNG
        """
        if 格式 is None:
            后缀 = os.path.splitext(str(文件名))[1].lower()
            格式 = "ps" if 后缀 == ".ps" else "png"
        格式 = "ps" if str(格式).lower().lstrip(".") in ("ps", "eps", "postscript") else "png"

        基础名 = os.path.splitext(str(文件名))[0]
        屏幕 = self.t.getscreen()
        self.t.hideturtle()
        屏幕.update()

        if 格式 == "ps":
            全名 = 基础名 + ".ps"
            文件夹 = os.path.dirname(os.path.abspath(全名))
            os.makedirs(文件夹, exist_ok=True)
            画布 = 屏幕.getcanvas()
            try:
                画布.postscript(file=全名, colormode="color")
            finally:
                self.t.showturtle()
            print(f"✅ 已保存：{全名}")
            return 全名

        全名 = 基础名 + ".png"
        文件夹 = os.path.dirname(os.path.abspath(全名))
        os.makedirs(文件夹, exist_ok=True)
        from PIL import Image
        临时ps = os.path.join(文件夹, ".turtle_tmp.ps")
        try:
            画布 = 屏幕.getcanvas()
            画布.postscript(file=临时ps, colormode="color")
            Image.open(临时ps).convert("RGBA").save(全名, "PNG")
        except Exception as 错:
            print(f"❌ 保存 PNG 失败：{错}")
            print("   提示：先 pip install pillow，或者改用 保存(文件名, 'ps')")
            return None
        finally:
            if os.path.exists(临时ps):
                os.remove(临时ps)
            self.t.showturtle()
        print(f"✅ 已保存：{全名}")
        return 全名

# =========================================================
# 界面（customtkinter）
# =========================================================

class 文件:
    """文件与文件夹操作。和顶层函数 续写文件/重写文件/查看文件 是同一套实现。"""

    @staticmethod
    def 存在(路径):
        """判断路径存不存在，返回 True / False。只判断，不动硬盘。"""
        return os.path.exists(路径)

    @staticmethod
    def 确保(路径):
        """文件夹不存在就建出来（原来 存在() 干的活）。"""
        if not os.path.exists(路径):
            os.makedirs(路径)

    @staticmethod
    def 续写(地点, 内容=""):
        return 续写文件(地点, 内容)

    @staticmethod
    def 重写(地点, 内容=""):
        return 重写文件(地点, 内容)

    @staticmethod
    def 查看(地点):
        return 查看文件(地点)


class 时间:
    """和时间有关的。和顶层函数 获取当前时间/获取时间戳 是同一套实现。"""

    @staticmethod
    def 当前():
        return 获取当前时间()

    @staticmethod
    def 时间戳():
        return 获取时间戳()

    @staticmethod
    def 等待(秒数):
        time.sleep(秒数)


class 随机:
    """和随机有关的。和顶层函数 随机抽一个/随机数字/打乱列表 是同一套实现。"""

    @staticmethod
    def 抽一个(列表):
        return 随机抽一个(列表)

    @staticmethod
    def 数字(最小值, 最大值):
        return 随机数字(最小值, 最大值)

    @staticmethod
    def 打乱(原列表):
        return 打乱列表(原列表)


class 系统:
    @staticmethod
    def 清屏():
        return 清空屏幕()

    @staticmethod
    def 弹窗(内容, 标题="消息"):
        return 弹出消息(内容, 标题)

    @staticmethod
    def 暂停(提示="按回车键继续..."):
        return 暂停程序(提示)


class 执行:
    @staticmethod
    def 系统(命令内容):
        """跑系统命令，输出直接打屏幕"""
        os.system(命令内容)

    @staticmethod
    def 拿输出(命令内容):
        """跑系统命令，返回输出"""
        结果 = subprocess.run(命令内容, shell=True, capture_output=True, text=True,
                              encoding="gbk" if os.name == "nt" else "utf-8",
                              errors="replace")
        return 结果.stdout

    @staticmethod
    def 后台跑(命令内容):
        """跑系统命令，不阻塞，返回进程对象"""
        进程 = subprocess.Popen(命令内容, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return 进程

    @staticmethod
    def 代码(代码内容, 变量=None):
        """运行一段 Python 代码。

        :param 变量: 传一个 dict 进来，代码里能拿到它里面的东西，跑完也在这里。
        """
        exec(代码内容, 变量 if 变量 is not None else {})

    @staticmethod
    def 代码并拿结果(代码内容, 变量=None):
        """运行 Python 代码，返回变量的 dict（已过滤掉 __builtins__ 这类内部名字）。

        注意：要先 import 的东西也能带出来，
        例如 代码并拿结果("import math; 半径 = math.pi") 会拿到 {'math':..., '半径': 3.14...}。
        """
        局部变量 = {} if 变量 is None else 变量
        exec(代码内容, 局部变量, 局部变量)
        return {键: 值 for 键, 值 in 局部变量.items() if not 键.startswith("__")}

# =========================================================
# 字符与文本库
# =========================================================

小写字母表 = list(string.ascii_lowercase)
大写字母表 = list(string.ascii_uppercase)
所有数字符 = list(string.digits)
所有符号符 = list(string.punctuation)

class 字母:
    @staticmethod
    def 小写():
        return list(string.ascii_lowercase)

    @staticmethod
    def 大写():
        return list(string.ascii_uppercase)

    @staticmethod
    def 大小写混合():
        return list(string.ascii_letters)

    @staticmethod
    def 小写字符串():
        return string.ascii_lowercase

# =========================================================
# 语音播报工具（中英双语自动切换版）
# =========================================================
class 语音:
    @staticmethod
    def _选音色(声音列表, 内容):
        """按内容挑一个音色。

        规则：中文字符比英文字母多就用中文音色，否则用英文音色。
        以前是"只要有一个英文字母就算英文"，读中文带个词就变调，很难听。
        """
        if not 声音列表:
            return None
        中文字数 = sum(1 for 字符 in 内容 if '\u4e00' <= 字符 <= '\u9fff')
        英文字母数 = sum(1 for 字符 in 内容 if 字符.isascii() and 字符.isalpha())
        想用英文 = 英文字母数 > 中文字数
        for 声音 in 声音列表:
            名字 = f"{getattr(声音, 'name', '')} {getattr(声音, 'id', '')}".lower()
            是英文音色 = any(标记 in 名字 for 标记 in ("english", "en-us", "en_us", "en-gb", "en_gb", "zira", "david", "hazel"))
            是中文音色 = any(标记 in 名字 for 标记 in ("chinese", "zh-cn", "zh_cn", "huihui", "kangkang", "yaoyao", "xiaoxiao", "yaoyao"))
            if 想用英文 and 是英文音色:
                return 声音
            if not 想用英文 and 是中文音色:
                return 声音
        # 没找到对应的，就用列表第一个
        return 声音列表[0]

    @staticmethod
    def 说(内容, 语速=180):
        try:
            import pyttsx3
            引擎 = pyttsx3.init()
            引擎.setProperty('rate', 语速)
            内容 = str(内容)
            声音 = 语音._选音色(引擎.getProperty('voices'), 内容)
            if 声音 is not None:
                引擎.setProperty('voice', 声音.id)
            引擎.say(内容)
            引擎.runAndWait()
        except Exception as e:
            print(f"❌ 语音播报失败，请检查是否安装了 pyttsx3。错误信息: {e}")

# =========================================================
# 音频：播放 / 暂停 / 停止
#   音频.播放("歌")   放歌，程序不退出，一直循环，直到你 停止 或 关窗口
#   音频.暂停()       停一下，再叫一次接着放
#   音频.停止()       彻底停
# =========================================================
class 音频:
    """音频：播放 / 暂停 / 停止。"""

    _pygame = None
    _路径 = None
    _顺序 = []
    _第几个 = 0
    _看着 = None
    _循环 = True
    _音量 = 1.0
    _文件夹 = []

    @classmethod
    def _引擎(cls):
        if cls._pygame is None:
            os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
            import pygame
            pygame.mixer.init()
            cls._pygame = pygame
        return cls._pygame

    @classmethod
    def _找(cls, 名字):
        名字 = str(名字).strip()
        if os.path.isfile(名字):
            return os.path.abspath(名字)
        候选 = [名字]
        if not os.path.splitext(名字)[1]:
            候选 = [名字 + x for x in ("", ".mp3", ".ogg", ".wav", ".m4a", ".flac")]
        目录们 = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))] + cls._文件夹
        for 目录 in 目录们:
            for 子 in ("", "音频", "音乐"):
                for 名 in 候选:
                    全 = os.path.join(目录, 子, 名) if 子 else os.path.join(目录, 名)
                    if os.path.isfile(全):
                        return os.path.abspath(全)
        return None

    @classmethod
    def _放一首(cls, 名字):
        路径 = 名字 if os.path.isfile(str(名字)) else cls._找(名字)
        if not 路径:
            print(f"❌ 找不到音频文件：{名字}")
            return False
        try:
            cls._引擎().mixer.music.load(路径)
            cls._引擎().mixer.music.set_volume(cls._音量)
            cls._引擎().mixer.music.play()
            cls._路径 = 路径
            return True
        except Exception as 错:
            print(f"❌ 播放失败：{错}")
            return False

    @classmethod
    def _盯着(cls):
        while True:
            time.sleep(0.05)
            顺序 = cls._顺序
            if not 顺序:
                return
            try:
                if cls._引擎().mixer.music.get_busy():
                    continue
            except Exception:
                return
            下一个 = cls._第几个 + 1
            if 下一个 >= len(顺序):
                if not cls._循环:
                    cls._顺序 = []
                    cls._第几个 = 0
                    cls._路径 = None
                    return
                下一个 = 0
            cls._第几个 = 下一个
            cls._放一首(顺序[cls._第几个])

    @classmethod
    def 播放(cls, 歌名="", 第二首="", 第三首="", 循环=True, 音量大小=1.0):
        """放歌，马上返回，后面的代码照常跑。

        :param 歌名: 歌名（写不写扩展名都行）或完整路径，也可以给一个列表。
        :type 歌名: str | list[str]
        :param 第二首: 想连着放第二首就填这里，放完第一首自动接上。
        :type 第二首: str | list[str]
        :param 第三首: 第三首，同上。
        :type 第三首: str | list[str]
        :param 循环: 放完以后怎么办。
                     True = 循环，一直放下去（默认）；
                     False = 只放一次，放完就结束。
        :type 循环: bool
        :param 音量大小: 音量，0.0 ~ 1.0，1.0 是最大。
        :type 音量大小: float
        :return: 成功开始播放 True，找不到文件或出错 False。
        :rtype: bool

        例子：
            音频.播放("蝴蝶步")                  循环放，程序结束时自动停
            音频.播放("蝴蝶步", 循环=False)      只放一次
            音频.播放("歌1", "歌2", 音量大小=0.5) 两首轮着放，音量一半
            音频.播放(["歌1", "歌2"])            列表也行
        """
        全部 = []
        for 一首 in (歌名, 第二首, 第三首):
            if isinstance(一首, (list, tuple)):
                全部.extend(一首)
            elif 一首:
                全部.append(一首)
        if not 全部:
            return False
        顺序 = []
        额外部件 = []
        for 名字 in 全部:
            if isinstance(名字, bool):
                额外部件.append(名字)
            elif isinstance(名字, (int, float)):
                额外部件.append(float(名字))
            elif isinstance(名字, (list, tuple)):
                顺序.extend([str(x) for x in 名字 if x])
            elif 名字:
                顺序.append(名字)
        # 也支持按位置写：音频.播放("歌", False, 0.5)
        for 部件 in 额外部件:
            if isinstance(部件, bool):
                循环 = 部件
            else:
                音量大小 = 部件
        顺序 = [str(x) for x in 顺序 if x]
        if not 顺序:
            return False
        cls._音量 = max(0.0, min(1.0, float(音量大小)))
        cls.停止()
        if not cls._放一首(顺序[0]):
            return False
        cls._顺序 = 顺序
        cls._第几个 = 0
        cls._循环 = bool(循环)
        if cls._循环 or len(顺序) > 1:
            cls._看着 = threading.Thread(target=cls._盯着, daemon=True)
            cls._看着.start()
        return True
    @classmethod
    def 暂停(cls):
        """停一下；再叫一次接着放。"""
        if cls._路径 is None:
            return False
        音乐 = cls._引擎().mixer.music
        if 音乐.get_busy():
            音乐.pause()
        else:
            音乐.unpause()
        return True

    @classmethod
    def 停止(cls):
        """彻底停，下次播放从头开始。"""
        cls._顺序 = []
        cls._第几个 = 0
        if cls._pygame is not None:
            try:
                cls._pygame.mixer.music.stop()
                cls._pygame.mixer.music.unload()
            except Exception:
                pass
        cls._路径 = None
        return True

    @classmethod
    def _守着(cls):
        """主程序跑完以后，靠这个线程让进程别退出，声音才留得住。按 Ctrl+C 结束。"""
        try:
            while True:
                time.sleep(0.5)
        except KeyboardInterrupt:
            cls.停止()
            raise


def 播放音频(*名字们, 循环=True, 音量大小=1.0):
    return 音频.播放(*名字们, 循环=循环, 音量大小=音量大小)


def 停止音频():
    return 音频.停止()


def _守着音乐():
    try:
        while 音频._路径 is not None or 音频._顺序:
            time.sleep(0.5)
    except KeyboardInterrupt:
        音频.停止()
    except Exception:
        pass


def _进程别退出():
    """程序跑完后不马上关掉：音乐还在放就一直留着，按 Ctrl+C 走。"""
    if 音频._路径 is not None or 音频._顺序:
        try:
            _守着音乐()
        finally:
            音频.停止()


atexit.register(_进程别退出)


# =========================================================
# 字典存取库（用于保存游戏存档）
# =========================================================
class 字典库:
    @staticmethod
    def 存(路径, 数据字典):
        import json
        import os
        文件夹路径 = os.path.dirname(路径)
        if 文件夹路径 and not os.path.exists(文件夹路径):
            os.makedirs(文件夹路径)
        try:
            with open(路径, "w", encoding="utf-8") as 笔:
                json.dump(数据字典, 笔, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"❌ 存档失败: {e}")
            return False

    @staticmethod
    def 读(路径):
        import json
        import os
        if not os.path.exists(路径):
            return None
        try:
            with open(路径, "r", encoding="utf-8") as 笔:
                return json.load(笔)
        except Exception as e:
            print(f"❌ 读档损坏: {e}")
            return None

    @staticmethod
    def 删(路径):
        if os.path.exists(路径):
            os.remove(路径)
            return True
        return False

# =========================================================
# AI 对话（云端 DeepSeek / 本地 Ollama）
# =========================================================
class AI:
    def __init__(self, 密钥="", 本地=False):
        from openai import OpenAI
        self.本地 = 本地
        self.密钥 = 密钥
        if 本地:
            self.client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
        else:
            self.client = OpenAI(api_key=密钥, base_url="https://api.deepseek.com")

    # ---------- 记忆文件 ----------
    def _读记忆(self, 路径, 人设):
        if 路径 and os.path.exists(路径):
            try:
                with open(路径, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (OSError, ValueError):
                pass
        return [{"role": "system", "content": 人设}]

    def _写记忆(self, 路径, 消息列表):
        if not 路径:
            return
        os.makedirs(os.path.dirname(路径) or ".", exist_ok=True)
        with open(路径, "w", encoding="utf-8") as f:
            json.dump(消息列表, f, ensure_ascii=False, indent=4)

    # ---------- 主接口 ----------
    def 聊(self, 话, 记忆名=None, 人设="你是一个聪明的助手", 选="n"):
        """跟 AI 说一句话，返回它的回答。

        :param 记忆名: 填了就会把对话存到 AI记忆/<记忆名>.json，下次接着聊。
        :param 选: "y" 用更强但更慢的模型，其它值用快的。
        """
        深度 = 选.strip().lower() == "y"
        if self.本地:
            模型 = "qwen3.5:4b"
        else:
            模型 = "deepseek-v4-pro" if 深度 else "deepseek-flash"

        路径 = f"AI记忆/{记忆名}.json" if 记忆名 else None
        消息列表 = self._读记忆(路径, 人设)
        消息列表.append({"role": "user", "content": 话})

        参数 = {"model": 模型, "messages": 消息列表}
        if 深度:
            参数["reasoning_effort"] = "high"
            参数["extra_body"] = {"thinking": {"type": "enabled"}}

        try:
            response = self.client.chat.completions.create(**参数)
            回答 = response.choices[0].message.content
        except Exception as e:
            # 本地失败时，如果填了密钥就自动改用云端
            if self.本地 and self.密钥:
                try:
                    from openai import OpenAI
                    云端 = OpenAI(api_key=self.密钥, base_url="https://api.deepseek.com")
                    云端模型 = "deepseek-v4-pro" if 深度 else "deepseek-flash"
                    云端参数 = {"model": 云端模型, "messages": 消息列表}
                    if 深度:
                        云端参数["reasoning_effort"] = "high"
                        云端参数["extra_body"] = {"thinking": {"type": "enabled"}}
                    response = 云端.chat.completions.create(**云端参数)
                    回答 = response.choices[0].message.content
                except Exception as e2:
                    return f"❌ 本地和云端都连接失败: {e2}"
            else:
                return f"❌ 连接失败: {e}"

        消息列表.append({"role": "assistant", "content": 回答})
        self._写记忆(路径, 消息列表)
        return 回答

# =========================================================
# 界面引擎：基于 PySide6 的中文 GUI 组件
# =========================================================
from html import escape
from typing import Any, Callable, List, Optional, Tuple, Union
try:
    from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QPushButton,
                                   QLineEdit, QMessageBox, QSlider, QTextEdit,
                                   QProgressBar, QStyleOptionSlider, QStyle,
                                   QGraphicsDropShadowEffect, QMenu)
    from PySide6.QtGui import (QColor, QPalette, QFont, QPixmap, QLinearGradient,
                               QBrush, QPainter, QPen, QResizeEvent, QPaintEvent, QShowEvent)
    from PySide6.QtCore import (Qt, QPropertyAnimation, QRect, QEasingCurve,
                                QSequentialAnimationGroup, QAbstractAnimation)
    _界面可用 = True
except ImportError:
    # 没装 PySide6 也能用工具箱的非界面部分（打字机、文件、随机、AI……）
    _界面可用 = False
    QApplication = QWidget = QLabel = QPushButton = QLineEdit = QMessageBox = QSlider = QTextEdit = None
    QProgressBar = QStyleOptionSlider = QStyle = QGraphicsDropShadowEffect = QMenu = None
    QColor = QPalette = QFont = QPixmap = QLinearGradient = QBrush = QPainter = QPen = None
    QResizeEvent = QPaintEvent = QShowEvent = None
    Qt = QPropertyAnimation = QRect = QEasingCurve = QSequentialAnimationGroup = QAbstractAnimation = None

# =========================================================
# 底层背景与画板
# =========================================================
class 工业背景(QWidget):
    """深空渐变 + 40px 工程网格 + 宇宙噪点"""
    def __init__(self, 宽: int, 高: int, 背景: Union[str, List[str]], 背景方向: str = "垂直") -> None:
        super().__init__()
        self.背景 = 背景
        self.背景方向 = 背景方向
        palette = QPalette()
        if isinstance(背景, (list, tuple)):
            if 背景方向 == "垂直": grad = QLinearGradient(0, 0, 0, 高)
            elif 背景方向 == "水平": grad = QLinearGradient(0, 0, 宽, 0)
            elif 背景方向 == "反斜": grad = QLinearGradient(宽, 0, 0, 高)
            else: grad = QLinearGradient(0, 0, 宽, 高)
            grad.setColorAt(0.0, QColor(背景[0]))
            grad.setColorAt(1.0, QColor(背景[-1]))
            palette.setBrush(QPalette.Window, QBrush(grad))
        else:
            palette.setColor(QPalette.Window, QColor(背景))
        self.setPalette(palette)
        self.setAutoFillBackground(True)
        self.噪点图 = None
        self.网格间距 = 40

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if isinstance(self.背景, (list, tuple)):
            palette = self.palette()
            if self.背景方向 == "垂直": grad = QLinearGradient(0, 0, 0, self.height())
            elif self.背景方向 == "水平": grad = QLinearGradient(0, 0, self.width(), 0)
            elif self.背景方向 == "反斜": grad = QLinearGradient(self.width(), 0, 0, self.height())
            else: grad = QLinearGradient(0, 0, self.width(), self.height())
            grad.setColorAt(0.0, QColor(self.背景[0]))
            grad.setColorAt(1.0, QColor(self.背景[-1]))
            palette.setBrush(QPalette.Window, QBrush(grad))
            self.setPalette(palette)

    def _画噪点(self, 宽: int, 高: int) -> QPixmap:
        种子 = random.Random(20251113)
        图 = QPixmap(宽, 高)
        图.fill(QColor(0, 0, 0, 0))
        p = QPainter(图)
        p.setPen(Qt.NoPen)
        for _ in range(int(宽 * 高 / 90)):
            p.setBrush(QColor(255, 255, 255, 种子.randint(8, 26)))
            p.drawRect(种子.randint(0, 宽 - 1), 种子.randint(0, 高 - 1), 1, 1)
        p.end()
        return 图

    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        p = QPainter(self)
        宽, 高 = self.width(), self.height()
        p.setPen(QPen(QColor(0, 242, 254, 14), 1))
        for 横x in range(0, 宽, self.网格间距): p.drawLine(横x, 0, 横x, 高)
        for 竖y in range(0, 高, self.网格间距): p.drawLine(0, 竖y, 宽, 竖y)
        if self.噪点图 is None or self.噪点图.width() != 宽 or self.噪点图.height() != 高:
            self.噪点图 = self._画噪点(宽, 高)
        p.drawPixmap(0, 0, self.噪点图)
        p.end()


class 自适应背景(工业背景):
    def __init__(self, 主画布: "画布", 宽: int, 高: int, 背景: Union[str, List[str]], 背景方向: str = "垂直") -> None:
        super().__init__(宽, 高, 背景, 背景方向)
        self.主画布 = 主画布
    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self.主画布._重新布局()
    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self.主画布._重新布局()


# =========================================================
# 纯中文原生子类
# =========================================================
class MyLineEdit(QLineEdit):
    def 拿字(self) -> str: return self.text()
    def 清空(self) -> None: self.clear()
    
    def contextMenuEvent(self, event):
        菜单 = QMenu(self)
        菜单.setStyleSheet("QMenu { background-color: #1e1e23; color: white; border: 1px solid #444; } QMenu::item:selected { background-color: #00f2fe; color: black; }")
        菜单.addAction("撤销 (Ctrl+Z)", self.undo)
        菜单.addAction("重做 (Ctrl+Y)", self.redo)
        菜单.addSeparator()
        菜单.addAction("剪切 (Ctrl+X)", self.cut)
        菜单.addAction("复制 (Ctrl+C)", self.copy)
        菜单.addAction("粘贴 (Ctrl+V)", self.paste)
        菜单.addAction("删除", self.clear)
        菜单.addSeparator()
        菜单.addAction("全选 (Ctrl+A)", self.selectAll)
        菜单.exec(event.globalPos())


class MyTextEdit(QTextEdit):
    def 写(self, 内容: Any, 颜色: str = "#c9e8ff") -> None:
        时间戳 = f"[{time.strftime('%H:%M:%S')}] "
        if not 颜色.startswith("#"): 颜色 = "#c9e8ff"
        安全内容 = escape(str(内容)).replace("\n", "<br>")
        self.append(f'<span style="color:#5c7c99;">{时间戳}</span><span style="color:{颜色};">{安全内容}</span>')
        滚动条 = self.verticalScrollBar()
        滚动条.setValue(滚动条.maximum())
    def 清空(self) -> None: self.clear()
    def 设只读(self, 只读: bool = True) -> None:
        """设置是否只读。传 True 玩家就不能改，只能看；传 False 就能像记事本一样打字。"""
        self.setReadOnly(只读)

    def 是否只读(self) -> bool:
        """查询当前是不是只读状态"""
        return self.isReadOnly()
    
    def contextMenuEvent(self, event):
        菜单 = QMenu(self)
        菜单.setStyleSheet("QMenu { background-color: #1e1e23; color: white; border: 1px solid #444; } QMenu::item:selected { background-color: #00f2fe; color: black; }")
        菜单.addAction("复制 (Ctrl+C)", self.copy)
        菜单.addAction("全选 (Ctrl+A)", self.selectAll)
        菜单.addSeparator()
        菜单.addAction("清空全部", self.clear)
        菜单.exec(event.globalPos())


class MyProgressBar(QProgressBar):
    def 设值(self, 数字: int) -> None: self.setValue(数字)
    def 取值(self) -> int: return self.value()


class MySlider(QSlider):
    def 取值(self) -> int: return self.value()
    def 设值(self, 数字: int) -> None: self.setValue(数字)
    def 绑定动作(self, 函数) -> None: self.valueChanged.connect(函数)


# =========================================================
# 主画布控制器
# =========================================================
class 画布:
    def __init__(self, 宽: int = 800, 高: int = 600, 标题: str = "我的窗口", 背景: Union[str, List[str]] = ["#0a0f2c", "#5a1442"], 背景方向: str = "垂直") -> None:
        if not QApplication.instance(): self.app = QApplication(sys.argv)
        else: self.app = QApplication.instance()
        self.初始宽, self.初始高 = 宽, 高
        self.组件记录 = []
        self.窗口 = 自适应背景(self, 宽, 高, 背景, 背景方向)
        self.窗口.setWindowTitle(标题)
        self.窗口.resize(宽, 高)

    def _记组件(self, 组件: QWidget, x: int, y: int, 宽: int, 高: int) -> None:
        组件.原始x, 组件.原始y, 组件.原始宽, 组件.原始高 = x, y, 宽, 高
        窗口宽, 窗口高 = self.窗口.width() or 1, self.窗口.height() or 1
        self.组件记录.append([组件, x, y, 宽, 高, x/窗口宽, y/窗口高, 宽/窗口宽, 高/窗口高])

    def _重新布局(self) -> None:
        新宽, 新高 = self.窗口.width(), self.窗口.height()
        for 记录 in self.组件记录[:]:
            组件, 初始x, 初始y, 初始宽, 初始高, px, py, pw, ph = 记录
            try:
                组件.move(int(px * 新宽), int(py * 新高))
                组件.resize(max(1, int(pw * 新宽)), max(1, int(ph * 新高)))
            except RuntimeError:
                self.组件记录.remove(记录)
    def 隐藏(self, 组件: QWidget) -> None:
            """让组件在屏幕上消失（但对象还在内存里，随时可以再显示）"""
            组件.hide()

    def 显示组件(self, 组件: QWidget) -> None:
        """让被隐藏的组件重新出现"""
        组件.show()

    def 销毁(self, 组件: QWidget) -> None:
        """直接把组件彻底从内存里干掉！"""
        # 1. 从我们的自适应记录里删掉它，防止拉伸窗口时报错
        for 记录 in self.组件记录[:]:
            if 记录[0] == 组件:
                self.组件记录.remove(记录)
                break
        # 2. 调用 Qt 原生方法销毁
        组件.deleteLater()

    def _加阴影(self, 组件: QWidget, 模糊: int = 16, 偏移: Tuple[int, int] = (0, 3), 颜色: str = "#000000", 透明度: int = 100) -> None:
        影 = QGraphicsDropShadowEffect(组件)
        影.setBlurRadius(模糊)
        影.setOffset(偏移[0], 偏移[1])
        底色 = QColor(颜色)
        影.setColor(QColor(底色.red(), 底色.green(), 底色.blue(), 透明度))
        组件.setGraphicsEffect(影)

    def _套特效(self, 组件: QWidget, 特效: bool = True, 模糊: int = 16, 偏移: Tuple[int, int] = (0, 3), 透明度: int = 100) -> None:
        if 特效: self._加阴影(组件, 模糊, 偏移, 透明度)

    @staticmethod
    def _色片(色源: Union[str, List[str], Tuple[str, ...]], 方向: str = "对角") -> str:
        if isinstance(色源, (list, tuple)) and len(色源) >= 2:
            if 方向 == "垂直": 端点 = "x1:0, y1:0, x2:0, y2:1"
            elif 方向 == "水平": 端点 = "x1:0, y1:0, x2:1, y2:0"
            elif 方向 == "反斜": 端点 = "x1:1, y1:0, x2:0, y2:1"
            else: 端点 = "x1:0, y1:0, x2:1, y2:1"
            return f"qlineargradient({端点}, stop:0 {色源[0]}, stop:1 {色源[-1]})"
        return str(色源)

    def 字(self, 内容: str, x: int = 0, y: int = 0, 字号: int = 16, 颜色: str = "#ffffff", 粗体: bool = False, 特效: bool = True) -> QLabel:
        lbl = QLabel(内容, self.窗口)
        lbl.setStyleSheet(f"color: {颜色}; background: transparent;")
        font = QFont("微软雅黑", 字号)
        if 粗体: font.setBold(True)
        lbl.setFont(font)
        lbl.adjustSize()
        lbl.move(x, y)
        self._套特效(lbl, 特效, 模糊=14, 偏移=(0, 2), 透明度=90)
        self._记组件(lbl, x, y, lbl.width(), lbl.height())
        return lbl

    def 钮(self, 内容: str, x: int = 0, y: int = 0, 宽: int = 100, 高: int = 40, 点击: Optional[Callable[..., Any]] = None, 颜色: Union[str, List[str]] = "#ff4757", 渐变: Optional[List[str]] = None, 方向: str = "对角", 圆角: int = 8, 特效: bool = True) -> QPushButton:
        btn = QPushButton(内容, self.窗口)
        btn.resize(宽, 高)
        btn.move(x, y)
        色源 = 渐变 if 渐变 else 颜色
        if isinstance(色源, (list, tuple)) and len(色源) >= 2:
            bg_css = f"background-color: {self._色片(色源, 方向)};"
        else:
            bg_css = f"background-color: {色源};"
        btn.setStyleSheet(f"""
            QPushButton {{ {bg_css} color: white; border-radius: {圆角}px; border: 1px solid rgba(255,255,255,0.2); font-weight: bold; font-size: 14px; }}
            QPushButton:hover {{ border: 2px solid rgba(255,255,255,0.9); }}
            QPushButton:pressed {{ background-color: rgba(51, 51, 51, 0.85); border: 2px solid #00f2fe; }}
        """)
        self._套特效(btn, 特效)
        self._记组件(btn, x, y, 宽, 高)
        if 点击: btn.clicked.connect(点击)
        if 特效: btn.clicked.connect(lambda *args, 谁=btn: self.动缩(谁))
        return btn

    def 输入(self, x: int = 0, y: int = 0, 宽: int = 200, 高: int = 40, 提示: str = "", 密码: bool = False, 颜色: str = "#00f2fe", 圆角: int = 8, 特效: bool = True, 回车触发: Optional[Callable[..., Any]] = None) -> MyLineEdit:
        edit = MyLineEdit(self.窗口)
        edit.resize(宽, 高)
        edit.move(x, y)
        edit.setPlaceholderText(提示)
        if 密码: edit.setEchoMode(QLineEdit.Password)
        edit.setStyleSheet(f"""
            QLineEdit {{ background-color: rgba(30, 30, 35, 0.8); color: white; border-radius: {圆角}px; padding: 0 12px; border: 1px solid #444; }}
            QLineEdit:focus {{ border: 1px solid {颜色}; background-color: rgba(40, 40, 45, 0.9); }}
        """)
        self._套特效(edit, 特效, 模糊=12, 偏移=(0, 2), 透明度=80)
        self._记组件(edit, x, y, 宽, 高)
        if 回车触发:
            def 自动触发():
                文字 = edit.text().strip()
                if 文字:
                    edit.clear()
                    回车触发(文字)
            edit.returnPressed.connect(自动触发)
        return edit

    def 滑条(self, x: int = 0, y: int = 0, 宽: int = 200, 颜色: Union[str, List[str]] = "#00f2fe", 特效: bool = True) -> MySlider:
        class 完美滑条(MySlider):
            def mousePressEvent(self, event: Any) -> None:
                opt = QStyleOptionSlider()
                self.initStyleOption(opt)
                handle_rect = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderHandle, self)
                if handle_rect.contains(event.pos()): super().mousePressEvent(event)
            def mouseMoveEvent(self, event: Any) -> None:
                if event.buttons() == Qt.LeftButton: super().mouseMoveEvent(event)

        sld = 完美滑条(Qt.Horizontal, self.窗口)
        sld.resize(宽, 30)
        sld.move(x, y)
        sld.setMinimum(0)
        sld.setMaximum(100)
        if isinstance(颜色, (list, tuple)) and len(颜色) >= 2:
            sub_css = f"background-color: {self._色片(颜色, '水平')};"
            主色 = 颜色[0]
        else:
            sub_css = f"background-color: {颜色};"
            主色 = 颜色
        sld.setStyleSheet(f"""
            QSlider::groove:horizontal {{ height: 6px; background: #222; border-radius: 3px; }}
            QSlider::sub-page:horizontal {{ {sub_css} border-radius: 3px; }}
            QSlider::handle:horizontal {{ background: #fff; width: 14px; height: 14px; margin: -4px 0; border-radius: 7px; }}
            QSlider::handle:horizontal:hover {{ background: {主色}; }}
        """)
        self._套特效(sld, 特效, 模糊=12, 偏移=(0, 2), 透明度=70)
        self._记组件(sld, x, y, 宽, 30)
        return sld

    def 进度(self, x: int = 0, y: int = 0, 宽: int = 200, 高: int = 16, 颜色: Union[str, List[str]] = "#00f2fe", 特效: bool = True) -> MyProgressBar:
        bar = MyProgressBar(self.窗口)
        bar.resize(宽, 高)
        bar.move(x, y)
        bar.setTextVisible(True)
        bar.setAlignment(Qt.AlignCenter)
        bar.setFormat("%p%")
        bar.setMaximum(100)
        bar.setMinimum(0)
        if isinstance(颜色, (list, tuple)) and len(颜色) >= 2:
            chunk_css = f"background-color: {self._色片(颜色, '水平')};"
        else:
            chunk_css = f"background-color: {颜色};"
        bar.setStyleSheet(f"""
            QProgressBar {{ background-color: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 0px; text-align: center; color: #fff; font-weight: bold; font-size: 9px; }}
            QProgressBar::chunk {{ {chunk_css} border-radius: 0px; }}
        """)
        self._套特效(bar, 特效, 模糊=12, 偏移=(0, 2), 透明度=70)
        self._记组件(bar, x, y, 宽, 高)
        return bar

    def 日志(self, x: int = 0, y: int = 0, 宽: int = 300, 高: int = 100, 文字颜色: str = "#ffffff", 背景颜色: Union[str, List[str]] = "#000000", 圆角: int = 8, 特效: bool = True) -> MyTextEdit:
        txt = MyTextEdit(self.窗口)
        txt.resize(宽, 高)
        txt.move(x, y)
        if isinstance(背景颜色, (list, tuple)) and len(背景颜色) >= 2:
            渐变样式 = f"background-color: {self._色片(背景颜色, '垂直')};"
        else:
            渐变样式 = f"background-color: {背景颜色};"
        txt.setStyleSheet(f"""
            QTextEdit {{ {渐变样式} color: {文字颜色}; border: 1px solid rgba(255, 255, 255, 0.2); border-radius: {圆角}px; padding: 8px; font-family: 'Consolas'; font-size: 13px; }}
        """)
        self._套特效(txt, 特效, 模糊=20, 偏移=(0, 4), 透明度=90)
        self._记组件(txt, x, y, 宽, 高)
        return txt

    def 动(self, 组件: QWidget, 终点x: int, 终点y: int, 时长: int = 1000, 特效: str = "平滑") -> None:
        anim = QPropertyAnimation(组件, b"geometry")
        anim.setDuration(时长)
        anim.setStartValue(组件.geometry())
        anim.setEndValue(QRect(终点x, 终点y, 组件.width(), 组件.height()))
        if 特效 == "回弹": anim.setEasingCurve(QEasingCurve.OutBack)
        elif 特效 == "加速": anim.setEasingCurve(QEasingCurve.InQuad)
        elif 特效 == "减速": anim.setEasingCurve(QEasingCurve.OutQuad)
        else: anim.setEasingCurve(QEasingCurve.InOutQuad)
        anim.start()
        组件.anim = anim

    def 动缩(self, 按钮: QWidget, 比例: float = 0.95) -> None:
        现有 = getattr(按钮, "anim", None)
        if 现有 is not None and 现有.state() == QAbstractAnimation.State.Running: return
        当前 = 按钮.geometry()
        nw, nh = max(1, int(当前.width() * 比例)), max(1, int(当前.height() * 比例))
        nx, ny = 当前.x() + (当前.width() - nw) // 2, 当前.y() + (当前.height() - nh) // 2
        动画1 = QPropertyAnimation(按钮, b"geometry")
        动画1.setDuration(100)
        动画1.setStartValue(当前)
        动画1.setEndValue(QRect(nx, ny, nw, nh))
        动画1.setEasingCurve(QEasingCurve.OutQuad)
        动画2 = QPropertyAnimation(按钮, b"geometry")
        动画2.setDuration(100)
        动画2.setStartValue(QRect(nx, ny, nw, nh))
        动画2.setEndValue(当前)
        动画2.setEasingCurve(QEasingCurve.OutBack)
        组合 = QSequentialAnimationGroup(按钮)
        组合.addAnimation(动画1)
        组合.addPause(50)
        组合.addAnimation(动画2)
        组合.start()
        按钮.anim = 组合

    def 弹窗(self, 内容: Any, 标题: str = "提示") -> None:
        QMessageBox.information(self.窗口, 标题, str(内容))

    def 显示(self) -> None:
        """显示窗口并进入事件循环。

        窗口关掉后这个函数才返回，所以写在它后面的代码会在关窗口之后才跑。
        以前这里用 sys.exit()，会直接把整个程序杀掉；现在改成正常返回。
        """
        self.窗口.show()
        self.app.exec()

    def 立刻退出(self, 退出码: int = 0) -> None:
        """想真的结束程序就调这个。"""
        self.窗口.close()
        self.app.quit()
        sys.exit(退出码)