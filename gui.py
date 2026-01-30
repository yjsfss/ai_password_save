"""
GUI界面层 - 使用Tkinter构建跨平台界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from typing import Optional, Dict, Any
from datetime import datetime

from config import Config
from storage import SecureStorage
from recognition_engine import RecognitionEngine
from models import create_info_from_dict, INFO_TYPE_MAPPING
from utils import format_datetime, mask_sensitive_data, copy_to_clipboard, get_clipboard_text


class LoginWindow:
    """登录窗口"""
    
    def __init__(self, on_login_success):
        """
        初始化登录窗口
        :param on_login_success: 登录成功回调函数 (storage) -> None
        """
        self.on_login_success = on_login_success
        self.window = tk.Tk()
        self.window.title(f"{Config.APP_NAME} - 登录")
        self.window.geometry("400x250")
        self.window.resizable(False, False)
        
        # 居中窗口
        self.center_window()
        
        # 创建UI
        self.create_widgets()
    
    def center_window(self):
        """窗口居中"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """创建UI组件"""
        # 标题
        title_label = tk.Label(
            self.window,
            text=Config.APP_NAME,
            font=("Arial", 16, "bold"),
            fg=Config.COLORS["primary"]
        )
        title_label.pack(pady=20)
        
        # 提示信息
        info_label = tk.Label(
            self.window,
            text="请输入主密码以解锁数据库",
            font=("Arial", 10)
        )
        info_label.pack(pady=5)
        
        # 密码输入框
        password_frame = tk.Frame(self.window)
        password_frame.pack(pady=20, padx=40, fill=tk.X)
        
        tk.Label(password_frame, text="主密码:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.password_entry = tk.Entry(password_frame, show="*", font=("Arial", 12))
        self.password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.password_entry.focus()
        
        # 绑定回车键
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # 按钮框架
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=20)
        
        # 登录按钮
        login_btn = tk.Button(
            button_frame,
            text="解锁",
            command=self.login,
            bg=Config.COLORS["primary"],
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        )
        login_btn.pack(side=tk.LEFT, padx=5)
        
        # 退出按钮
        exit_btn = tk.Button(
            button_frame,
            text="退出",
            command=self.window.quit,
            font=("Arial", 10),
            width=10,
            cursor="hand2"
        )
        exit_btn.pack(side=tk.LEFT, padx=5)
    
    def login(self):
        """登录处理"""
        password = self.password_entry.get()
        
        if not password:
            messagebox.showwarning("警告", "请输入密码")
            return
        
        try:
            # 创建存储对象
            storage = SecureStorage(Config.get_db_path(), password)
            
            # 如果数据库为空，说明是首次使用，直接通过
            # 否则尝试验证密码
            if storage.list_info():
                if not storage.verify_password():
                    messagebox.showerror("错误", "密码错误，请重试")
                    self.password_entry.delete(0, tk.END)
                    return
            
            # 登录成功
            self.window.destroy()
            self.on_login_success(storage)
        except Exception as e:
            messagebox.showerror("错误", f"登录失败: {str(e)}")
    
    def run(self):
        """运行窗口"""
        self.window.mainloop()


class MainWindow:
    """主窗口"""
    
    def __init__(self, storage: SecureStorage):
        """
        初始化主窗口
        :param storage: 存储对象
        """
        self.storage = storage
        self.recognition_engine = RecognitionEngine()
        
        self.window = tk.Tk()
        self.window.title(Config.APP_NAME)
        self.window.geometry(f"{Config.WINDOW_WIDTH}x{Config.WINDOW_HEIGHT}")
        self.window.minsize(Config.WINDOW_MIN_WIDTH, Config.WINDOW_MIN_HEIGHT)
        
        # 当前选中的信息
        self.current_info = None
        
        # 创建UI
        self.create_widgets()
        
        # 加载数据
        self.refresh_list()
    
    def create_widgets(self):
        """创建UI组件"""
        # 顶部工具栏
        self.create_toolbar()
        
        # 主内容区域（分为左右两部分）
        self.create_main_content()
        
        # 底部状态栏
        self.create_statusbar()
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = tk.Frame(self.window, bg=Config.COLORS["light"], height=60)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # 粘贴识别按钮
        paste_btn = tk.Button(
            toolbar,
            text="📋 粘贴识别",
            command=self.paste_and_recognize,
            bg=Config.COLORS["primary"],
            fg="white",
            font=("Arial", 10, "bold"),
            cursor="hand2",
            width=12
        )
        paste_btn.pack(side=tk.LEFT, padx=5)
        
        # 手动输入按钮
        input_btn = tk.Button(
            toolbar,
            text="✏️ 手动输入",
            command=self.manual_input,
            font=("Arial", 10),
            cursor="hand2",
            width=12
        )
        input_btn.pack(side=tk.LEFT, padx=5)
        
        # 刷新按钮
        refresh_btn = tk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.refresh_list,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # 统计按钮
        stats_btn = tk.Button(
            toolbar,
            text="📊 统计",
            command=self.show_statistics,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        )
        stats_btn.pack(side=tk.LEFT, padx=5)
        
        # 导出按钮
        export_btn = tk.Button(
            toolbar,
            text="💾 导出",
            command=self.export_data,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        )
        export_btn.pack(side=tk.LEFT, padx=5)
    
    def create_main_content(self):
        """创建主内容区域"""
        main_frame = tk.Frame(self.window)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 左侧面板（列表）
        self.create_left_panel(main_frame)
        
        # 右侧面板（详情）
        self.create_right_panel(main_frame)
    
    def create_left_panel(self, parent):
        """创建左侧面板"""
        left_frame = tk.Frame(parent, width=350)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        
        # 搜索和过滤
        filter_frame = tk.Frame(left_frame)
        filter_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))
        
        # 类型过滤
        tk.Label(filter_frame, text="类型:", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        self.type_filter = ttk.Combobox(
            filter_frame,
            values=Config.INFO_TYPES,
            state="readonly",
            width=12,
            font=("Arial", 9)
        )
        self.type_filter.set("全部")
        self.type_filter.pack(side=tk.LEFT, padx=5)
        self.type_filter.bind('<<ComboboxSelected>>', lambda e: self.refresh_list())
        
        # 搜索框
        tk.Label(filter_frame, text="搜索:", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        self.search_entry = tk.Entry(filter_frame, font=("Arial", 9))
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.refresh_list())
        
        # 列表
        list_frame = tk.Frame(left_frame)
        list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # 滚动条
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox
        self.info_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 10),
            selectmode=tk.SINGLE
        )
        self.info_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.info_listbox.yview)
        
        # 绑定选择事件
        self.info_listbox.bind('<<ListboxSelect>>', self.on_item_selected)
        
        # 绑定双击事件
        self.info_listbox.bind('<Double-Button-1>', lambda e: self.view_detail())
    
    def create_right_panel(self, parent):
        """创建右侧面板"""
        right_frame = tk.Frame(parent)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # 标题
        title_frame = tk.Frame(right_frame)
        title_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))
        
        self.detail_title = tk.Label(
            title_frame,
            text="详情信息",
            font=("Arial", 14, "bold"),
            fg=Config.COLORS["primary"]
        )
        self.detail_title.pack(side=tk.LEFT)
        
        # 操作按钮
        btn_frame = tk.Frame(title_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(
            btn_frame,
            text="编辑",
            command=self.edit_info,
            font=("Arial", 9),
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            btn_frame,
            text="删除",
            command=self.delete_info,
            font=("Arial", 9),
            fg=Config.COLORS["danger"],
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)
        
        # 详情显示区域
        detail_frame = tk.Frame(right_frame)
        detail_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # 使用Text组件显示详情
        scrollbar = tk.Scrollbar(detail_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.detail_text = tk.Text(
            detail_frame,
            wrap=tk.WORD,
            font=("Arial", 10),
            yscrollcommand=scrollbar.set,
            state=tk.DISABLED
        )
        self.detail_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.detail_text.yview)
        
        # 配置标签样式
        self.detail_text.tag_configure("title", font=("Arial", 12, "bold"), foreground=Config.COLORS["primary"])
        self.detail_text.tag_configure("label", font=("Arial", 10, "bold"))
        self.detail_text.tag_configure("value", font=("Arial", 10))
        self.detail_text.tag_configure("sensitive", font=("Arial", 10), foreground=Config.COLORS["danger"])
    
    def create_statusbar(self):
        """创建状态栏"""
        statusbar = tk.Frame(self.window, bg=Config.COLORS["light"], height=30)
        statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = tk.Label(
            statusbar,
            text="就绪",
            bg=Config.COLORS["light"],
            font=("Arial", 9),
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
    
    def paste_and_recognize(self):
        """粘贴并识别"""
        # 获取剪贴板内容
        text = get_clipboard_text()
        
        if not text:
            messagebox.showwarning("警告", "剪贴板为空")
            return
        
        # 显示识别对话框
        self.show_recognition_dialog(text)
    
    def manual_input(self):
        """手动输入"""
        # 显示输入对话框
        dialog = InputDialog(self.window, self.storage)
        self.window.wait_window(dialog.window)
        
        # 刷新列表
        self.refresh_list()
    
    def show_recognition_dialog(self, text: str):
        """显示识别对话框"""
        # 识别文本
        info, confidence = self.recognition_engine.recognize(text)
        
        if not info:
            messagebox.showinfo("提示", "无法识别文本类型，请手动输入")
            return
        
        # 显示识别结果对话框
        dialog = RecognitionDialog(self.window, info, confidence, self.storage)
        self.window.wait_window(dialog.window)
        
        # 刷新列表
        self.refresh_list()
    
    def refresh_list(self):
        """刷新列表"""
        # 获取过滤条件
        info_type = self.type_filter.get()
        search_query = self.search_entry.get().strip()
        
        # 查询数据
        if info_type == "全部":
            info_type = None
        
        if not search_query:
            search_query = None
        
        info_list = self.storage.list_info(info_type, search_query)
        
        # 清空列表
        self.info_listbox.delete(0, tk.END)
        
        # 填充列表
        for info_dict in info_list:
            info_obj = create_info_from_dict(info_dict)
            display_text = f"[{info_obj.info_type}] {info_obj.get_display_title()}"
            self.info_listbox.insert(tk.END, display_text)
        
        # 更新状态栏
        self.update_status(f"共 {len(info_list)} 条记录")
    
    def on_item_selected(self, event):
        """列表项选择事件"""
        selection = self.info_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        
        # 获取数据
        info_type = self.type_filter.get()
        search_query = self.search_entry.get().strip()
        
        if info_type == "全部":
            info_type = None
        if not search_query:
            search_query = None
        
        info_list = self.storage.list_info(info_type, search_query)
        
        if index < len(info_list):
            self.current_info = info_list[index]
            self.display_detail(self.current_info)
    
    def display_detail(self, info_dict: Dict[str, Any]):
        """显示详情"""
        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete(1.0, tk.END)
        
        info_obj = create_info_from_dict(info_dict)
        
        # 显示标题
        self.detail_text.insert(tk.END, f"{info_obj.get_display_title()}\n\n", "title")
        
        # 显示字段
        for key, value in info_dict.items():
            if key in ['id', 'info_type', 'raw_text', 'created_at', 'updated_at', 'tags', 'notes']:
                continue
            
            if not value:
                continue
            
            # 字段标签
            label = key.replace('_', ' ').title()
            self.detail_text.insert(tk.END, f"{label}: ", "label")
            
            # 字段值（敏感信息遮蔽）
            if key in ['password', 'cvv', 'id_number']:
                masked_value = mask_sensitive_data(str(value))
                self.detail_text.insert(tk.END, f"{masked_value}\n", "sensitive")
            else:
                self.detail_text.insert(tk.END, f"{value}\n", "value")
        
        # 显示备注
        if info_dict.get('notes'):
            self.detail_text.insert(tk.END, "\n备注:\n", "label")
            self.detail_text.insert(tk.END, f"{info_dict['notes']}\n", "value")
        
        # 显示时间信息
        self.detail_text.insert(tk.END, "\n", "value")
        self.detail_text.insert(tk.END, f"创建时间: {format_datetime(info_dict.get('created_at', ''))}\n", "value")
        self.detail_text.insert(tk.END, f"更新时间: {format_datetime(info_dict.get('updated_at', ''))}\n", "value")
        
        # 显示原始文本
        if info_dict.get('raw_text'):
            self.detail_text.insert(tk.END, "\n原始文本:\n", "label")
            self.detail_text.insert(tk.END, f"{info_dict['raw_text']}\n", "value")
        
        self.detail_text.config(state=tk.DISABLED)
    
    def view_detail(self):
        """查看详情（双击）"""
        if not self.current_info:
            return
        
        # 显示详情对话框
        DetailDialog(self.window, self.current_info)
    
    def edit_info(self):
        """编辑信息"""
        if not self.current_info:
            messagebox.showwarning("警告", "请先选择一条记录")
            return
        
        # 显示编辑对话框
        dialog = EditDialog(self.window, self.current_info, self.storage)
        self.window.wait_window(dialog.window)
        
        # 刷新列表
        self.refresh_list()
    
    def delete_info(self):
        """删除信息"""
        if not self.current_info:
            messagebox.showwarning("警告", "请先选择一条记录")
            return
        
        # 确认删除
        if messagebox.askyesno("确认", "确定要删除这条记录吗？"):
            info_id = self.current_info.get('id')
            if self.storage.delete_info(info_id):
                messagebox.showinfo("成功", "删除成功")
                self.current_info = None
                self.detail_text.config(state=tk.NORMAL)
                self.detail_text.delete(1.0, tk.END)
                self.detail_text.config(state=tk.DISABLED)
                self.refresh_list()
            else:
                messagebox.showerror("错误", "删除失败")
    
    def show_statistics(self):
        """显示统计信息"""
        stats = self.storage.get_statistics()
        
        msg = "统计信息:\n\n"
        for info_type, count in stats.items():
            msg += f"{info_type}: {count} 条\n"
        
        messagebox.showinfo("统计", msg)
    
    def export_data(self):
        """导出数据"""
        file_path = filedialog.asksaveasfilename(
            title="导出数据",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            if self.storage.export_unencrypted(file_path):
                messagebox.showinfo("成功", f"数据已导出到: {file_path}\n\n警告: 导出的文件未加密，请妥善保管！")
            else:
                messagebox.showerror("错误", "导出失败")
    
    def update_status(self, message: str):
        """更新状态栏"""
        self.status_label.config(text=message)
    
    def run(self):
        """运行窗口"""
        self.window.mainloop()


class RecognitionDialog:
    """识别结果对话框"""
    
    def __init__(self, parent, info, confidence: float, storage: SecureStorage):
        """
        初始化识别结果对话框
        :param parent: 父窗口
        :param info: 识别出的信息对象
        :param confidence: 置信度
        :param storage: 存储对象
        """
        self.info = info
        self.confidence = confidence
        self.storage = storage
        
        self.window = tk.Toplevel(parent)
        self.window.title("识别结果")
        self.window.geometry("600x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建UI组件"""
        # 标题
        title_frame = tk.Frame(self.window)
        title_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=10)
        
        tk.Label(
            title_frame,
            text=f"识别类型: {self.info.info_type}",
            font=("Arial", 14, "bold"),
            fg=Config.COLORS["primary"]
        ).pack(side=tk.LEFT)
        
        tk.Label(
            title_frame,
            text=f"置信度: {self.confidence:.0%}",
            font=("Arial", 10),
            fg=Config.COLORS["success"] if self.confidence >= 0.7 else Config.COLORS["warning"]
        ).pack(side=tk.RIGHT)
        
        # 字段编辑区域
        fields_frame = tk.Frame(self.window)
        fields_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 创建滚动区域
        canvas = tk.Canvas(fields_frame)
        scrollbar = tk.Scrollbar(fields_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 创建字段编辑器
        self.field_entries = {}
        info_dict = self.info.to_dict()
        
        row = 0
        for key, value in info_dict.items():
            if key in ['info_type', 'created_at', 'updated_at', 'tags']:
                continue
            
            label = key.replace('_', ' ').title()
            
            tk.Label(scrollable_frame, text=f"{label}:", font=("Arial", 10)).grid(
                row=row, column=0, sticky=tk.W, padx=5, pady=5
            )
            
            if key == 'raw_text' or key == 'notes':
                # 多行文本
                text_widget = tk.Text(scrollable_frame, height=3, font=("Arial", 10))
                text_widget.insert(1.0, str(value) if value else "")
                text_widget.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
                self.field_entries[key] = text_widget
            else:
                # 单行文本
                entry = tk.Entry(scrollable_frame, font=("Arial", 10))
                entry.insert(0, str(value) if value else "")
                entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
                self.field_entries[key] = entry
            
            row += 1
        
        scrollable_frame.columnconfigure(1, weight=1)
        
        # 按钮
        button_frame = tk.Frame(self.window)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=10)
        
        tk.Button(
            button_frame,
            text="保存",
            command=self.save,
            bg=Config.COLORS["success"],
            fg="white",
            font=("Arial", 10, "bold"),
            cursor="hand2",
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="取消",
            command=self.window.destroy,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        ).pack(side=tk.LEFT, padx=5)
    
    def save(self):
        """保存信息"""
        # 收集字段值
        info_dict = self.info.to_dict()
        
        for key, widget in self.field_entries.items():
            if isinstance(widget, tk.Text):
                info_dict[key] = widget.get(1.0, tk.END).strip()
            else:
                info_dict[key] = widget.get().strip()
        
        # 更新时间
        info_dict['updated_at'] = datetime.now().isoformat()
        
        # 保存到数据库
        try:
            self.storage.save_info(info_dict)
            messagebox.showinfo("成功", "保存成功")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")


class InputDialog:
    """手动输入对话框"""
    
    def __init__(self, parent, storage: SecureStorage):
        """
        初始化输入对话框
        :param parent: 父窗口
        :param storage: 存储对象
        """
        self.storage = storage
        
        self.window = tk.Toplevel(parent)
        self.window.title("手动输入")
        self.window.geometry("500x400")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建UI组件"""
        # 类型选择
        type_frame = tk.Frame(self.window)
        type_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=10)
        
        tk.Label(type_frame, text="信息类型:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.type_combo = ttk.Combobox(
            type_frame,
            values=[t for t in Config.INFO_TYPES if t != "全部"],
            state="readonly",
            font=("Arial", 10)
        )
        self.type_combo.set("快递")
        self.type_combo.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.type_combo.bind('<<ComboboxSelected>>', self.on_type_changed)
        
        # 字段编辑区域
        self.fields_frame = tk.Frame(self.window)
        self.fields_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 按钮
        button_frame = tk.Frame(self.window)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=10)
        
        tk.Button(
            button_frame,
            text="保存",
            command=self.save,
            bg=Config.COLORS["success"],
            fg="white",
            font=("Arial", 10, "bold"),
            cursor="hand2",
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="取消",
            command=self.window.destroy,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        # 初始化字段
        self.create_fields()
    
    def on_type_changed(self, event=None):
        """类型改变事件"""
        self.create_fields()
    
    def create_fields(self):
        """创建字段编辑器"""
        # 清空现有字段
        for widget in self.fields_frame.winfo_children():
            widget.destroy()
        
        # 获取选中的类型
        info_type = self.type_combo.get()
        info_class = INFO_TYPE_MAPPING.get(info_type)
        
        if not info_class:
            return
        
        # 创建默认实例
        info_obj = info_class(raw_text="")
        info_dict = info_obj.to_dict()
        
        # 创建字段
        self.field_entries = {}
        row = 0
        
        for key, value in info_dict.items():
            if key in ['info_type', 'created_at', 'updated_at', 'tags']:
                continue
            
            label = key.replace('_', ' ').title()
            
            tk.Label(self.fields_frame, text=f"{label}:", font=("Arial", 10)).grid(
                row=row, column=0, sticky=tk.W, padx=5, pady=5
            )
            
            if key == 'raw_text' or key == 'notes':
                text_widget = tk.Text(self.fields_frame, height=3, font=("Arial", 10))
                text_widget.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
                self.field_entries[key] = text_widget
            else:
                entry = tk.Entry(self.fields_frame, font=("Arial", 10))
                entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
                self.field_entries[key] = entry
            
            row += 1
        
        self.fields_frame.columnconfigure(1, weight=1)
    
    def save(self):
        """保存信息"""
        info_type = self.type_combo.get()
        info_class = INFO_TYPE_MAPPING.get(info_type)
        
        if not info_class:
            messagebox.showwarning("警告", "请选择信息类型")
            return
        
        # 收集字段值
        info_obj = info_class(raw_text="")
        info_dict = info_obj.to_dict()
        
        for key, widget in self.field_entries.items():
            if isinstance(widget, tk.Text):
                info_dict[key] = widget.get(1.0, tk.END).strip()
            else:
                info_dict[key] = widget.get().strip()
        
        # 保存
        try:
            self.storage.save_info(info_dict)
            messagebox.showinfo("成功", "保存成功")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")


class EditDialog:
    """编辑对话框"""
    
    def __init__(self, parent, info_dict: Dict[str, Any], storage: SecureStorage):
        """
        初始化编辑对话框
        :param parent: 父窗口
        :param info_dict: 信息字典
        :param storage: 存储对象
        """
        self.info_dict = info_dict
        self.storage = storage
        
        self.window = tk.Toplevel(parent)
        self.window.title("编辑信息")
        self.window.geometry("600x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建UI组件"""
        # 标题
        tk.Label(
            self.window,
            text=f"编辑 {self.info_dict.get('info_type', '')} 信息",
            font=("Arial", 14, "bold"),
            fg=Config.COLORS["primary"]
        ).pack(side=tk.TOP, pady=10)
        
        # 字段编辑区域
        fields_frame = tk.Frame(self.window)
        fields_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 创建滚动区域
        canvas = tk.Canvas(fields_frame)
        scrollbar = tk.Scrollbar(fields_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 创建字段编辑器
        self.field_entries = {}
        row = 0
        
        for key, value in self.info_dict.items():
            if key in ['id', 'info_type', 'created_at', 'updated_at', 'tags']:
                continue
            
            label = key.replace('_', ' ').title()
            
            tk.Label(scrollable_frame, text=f"{label}:", font=("Arial", 10)).grid(
                row=row, column=0, sticky=tk.W, padx=5, pady=5
            )
            
            if key == 'raw_text' or key == 'notes':
                text_widget = tk.Text(scrollable_frame, height=3, font=("Arial", 10))
                text_widget.insert(1.0, str(value) if value else "")
                text_widget.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
                self.field_entries[key] = text_widget
            else:
                entry = tk.Entry(self.fields_frame, font=("Arial", 10))
                entry.insert(0, str(value) if value else "")
                entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
                self.field_entries[key] = entry
            
            row += 1
        
        scrollable_frame.columnconfigure(1, weight=1)
        
        # 按钮
        button_frame = tk.Frame(self.window)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=10)
        
        tk.Button(
            button_frame,
            text="保存",
            command=self.save,
            bg=Config.COLORS["success"],
            fg="white",
            font=("Arial", 10, "bold"),
            cursor="hand2",
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="取消",
            command=self.window.destroy,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        ).pack(side=tk.LEFT, padx=5)
    
    def save(self):
        """保存修改"""
        # 收集字段值
        for key, widget in self.field_entries.items():
            if isinstance(widget, tk.Text):
                self.info_dict[key] = widget.get(1.0, tk.END).strip()
            else:
                self.info_dict[key] = widget.get().strip()
        
        # 更新时间
        self.info_dict['updated_at'] = datetime.now().isoformat()
        
        # 保存
        try:
            info_id = self.info_dict.get('id')
            self.storage.update_info(info_id, self.info_dict)
            messagebox.showinfo("成功", "保存成功")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")


class DetailDialog:
    """详情对话框"""
    
    def __init__(self, parent, info_dict: Dict[str, Any]):
        """
        初始化详情对话框
        :param parent: 父窗口
        :param info_dict: 信息字典
        """
        self.info_dict = info_dict
        
        self.window = tk.Toplevel(parent)
        self.window.title("详细信息")
        self.window.geometry("500x600")
        self.window.transient(parent)
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建UI组件"""
        info_obj = create_info_from_dict(self.info_dict)
        
        # 标题
        tk.Label(
            self.window,
            text=info_obj.get_display_title(),
            font=("Arial", 14, "bold"),
            fg=Config.COLORS["primary"]
        ).pack(side=tk.TOP, pady=10)
        
        # 详情区域
        detail_frame = tk.Frame(self.window)
        detail_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(detail_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text = tk.Text(detail_frame, wrap=tk.WORD, font=("Arial", 10), yscrollcommand=scrollbar.set)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text.yview)
        
        # 填充内容
        for key, value in self.info_dict.items():
            if key in ['id', 'info_type', 'created_at', 'updated_at', 'tags']:
                continue
            
            if not value:
                continue
            
            label = key.replace('_', ' ').title()
            text.insert(tk.END, f"{label}:\n", "label")
            
            # 添加复制按钮
            if key not in ['raw_text', 'notes']:
                copy_btn = tk.Button(
                    text,
                    text="📋",
                    command=lambda v=value: self.copy_value(v),
                    cursor="hand2"
                )
                text.window_create(tk.END, window=copy_btn)
            
            text.insert(tk.END, f"{value}\n\n", "value")
        
        text.insert(tk.END, f"\n创建时间: {format_datetime(self.info_dict.get('created_at', ''))}\n")
        text.insert(tk.END, f"更新时间: {format_datetime(self.info_dict.get('updated_at', ''))}\n")
        
        text.config(state=tk.DISABLED)
        text.tag_configure("label", font=("Arial", 10, "bold"))
        text.tag_configure("value", font=("Arial", 10))
        
        # 关闭按钮
        tk.Button(
            self.window,
            text="关闭",
            command=self.window.destroy,
            font=("Arial", 10),
            cursor="hand2",
            width=10
        ).pack(side=tk.BOTTOM, pady=10)
    
    def copy_value(self, value):
        """复制值到剪贴板"""
        if copy_to_clipboard(str(value)):
            messagebox.showinfo("成功", "已复制到剪贴板")


def run_app():
    """运行应用"""
    def on_login_success(storage):
        """登录成功回调"""
        main_window = MainWindow(storage)
        main_window.run()
    
    # 显示登录窗口
    login_window = LoginWindow(on_login_success)
    login_window.run()
