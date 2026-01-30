import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import base64
from models import Database
from security import SecurityManager
from extractor import SmartExtractor

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("智能敏感信息管理器")
        self.geometry("800x600")
        
        self.db = Database()
        self.security = SecurityManager()
        self.extractor = SmartExtractor()
        
        self.master_key = None
        self.is_authenticated = False
        
        self._setup_style()
        self._check_first_run()

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", rowheight=25)

    def _check_first_run(self):
        stored_hash = self.db.get_metadata("master_hash")
        if not stored_hash:
            self._setup_master_password()
        else:
            self._login()

    def _setup_master_password(self):
        messagebox.showinfo("初始化", "欢迎使用！请设置您的主密码。请务必牢记，丢失主密码将无法找回数据。")
        pwd = simpledialog.askstring("设置主密码", "请输入主密码:", show='*')
        if not pwd or len(pwd) < 6:
            messagebox.showerror("错误", "密码长度至少为 6 位")
            self.destroy()
            return
        
        salt = self.security.generate_salt()
        self.db.set_metadata("salt", base64.b64encode(salt).decode())
        
        master_hash = self.security.hash_master_password(pwd, salt)
        self.db.set_metadata("master_hash", master_hash)
        
        messagebox.showinfo("成功", "主密码设置成功！")
        self._login()

    def _login(self):
        pwd = simpledialog.askstring("登录", "请输入主密码以解锁:", show='*')
        if pwd is None:
            self.destroy()
            return
            
        salt = base64.b64decode(self.db.get_metadata("salt"))
        stored_hash = self.db.get_metadata("master_hash")
        
        current_hash = self.security.hash_master_password(pwd, salt)
        
        if current_hash == stored_hash:
            self.master_key = self.security.derive_key(pwd, salt)
            self.is_authenticated = True
            self._build_main_ui()
        else:
            messagebox.showerror("错误", "密码错误")
            self._login()

    def _build_main_ui(self):
        # 顶栏
        top_frame = ttk.Frame(self, padding="10")
        top_frame.pack(fill=tk.X)
        
        ttk.Button(top_frame, text="智能粘贴", command=self._smart_paste).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="刷新", command=self._refresh_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="删除选中", command=self._delete_selected).pack(side=tk.RIGHT, padx=5)

        # 列表区域
        self.tree = ttk.Treeview(self, columns=("category", "title", "time"), show='headings')
        self.tree.heading("category", text="类型")
        self.tree.heading("title", text="标题")
        self.tree.heading("time", text="创建时间")
        self.tree.column("category", width=100)
        self.tree.column("title", width=300)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.tree.bind("<Double-1>", self._show_detail)
        
        self._refresh_list()

    def _refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        entries = self.db.get_all_entries()
        for entry in entries:
            # entry: (id, category, title, encrypted_content, created_at)
            self.tree.insert("", tk.END, iid=entry[0], values=(entry[1], entry[2], entry[4]))

    def _smart_paste(self):
        text = simpledialog.askstring("智能粘贴", "请粘贴包含敏感信息的文本:")
        if not text:
            return
        
        result = self.extractor.extract(text)
        if not result:
            messagebox.showwarning("识别失败", "未能自动识别信息，请手动输入或尝试其他格式。")
            return
            
        # 弹出确认/编辑框
        self._show_extraction_confirm(result)

    def _show_extraction_confirm(self, result):
        confirm_win = tk.Toplevel(self)
        confirm_win.title(f"确认提取结果 - {result['category_name']}")
        confirm_win.geometry("400x350")
        
        fields_frame = ttk.Frame(confirm_win, padding="20")
        fields_frame.pack(fill=tk.BOTH, expand=True)
        
        entries_dict = {}
        
        ttk.Label(fields_frame, text="标题:").grid(row=0, column=0, sticky=tk.W, pady=2)
        title_entry = ttk.Entry(fields_frame, width=30)
        title_entry.insert(0, result['category_name'])
        title_entry.grid(row=0, column=1, pady=2)
        
        row = 1
        for key, value in result['data'].items():
            ttk.Label(fields_frame, text=f"{key}:").grid(row=row, column=0, sticky=tk.W, pady=2)
            ent = ttk.Entry(fields_frame, width=30)
            ent.insert(0, value)
            ent.grid(row=row, column=1, pady=2)
            entries_dict[key] = ent
            row += 1
            
        def save():
            final_data = {k: e.get() for k, e in entries_dict.items()}
            json_str = json.dumps(final_data)
            encrypted = self.security.encrypt(json_str, self.master_key)
            self.db.add_entry(result['category_name'], title_entry.get(), encrypted)
            self._refresh_list()
            confirm_win.destroy()
            messagebox.showinfo("成功", "已加密存储")

        ttk.Button(fields_frame, text="保存条目", command=save).grid(row=row, column=0, columnspan=2, pady=20)

    def _show_detail(self, event):
        item_id = self.tree.selection()[0]
        entries = self.db.get_all_entries()
        selected_entry = next((e for e in entries if str(e[0]) == str(item_id)), None)
        
        if not selected_entry:
            return
            
        encrypted_content = selected_entry[3]
        try:
            decrypted_str = self.security.decrypt(encrypted_content, self.master_key)
            data = json.loads(decrypted_str)
            
            detail_win = tk.Toplevel(self)
            detail_win.title(f"详情 - {selected_entry[2]}")
            detail_win.geometry("300x250")
            
            frame = ttk.Frame(detail_win, padding="20")
            frame.pack(fill=tk.BOTH)
            
            for k, v in data.items():
                row = ttk.Frame(frame)
                row.pack(fill=tk.X, pady=2)
                ttk.Label(row, text=f"{k}:", width=10, anchor=tk.W).pack(side=tk.LEFT)
                
                # 使用 Entry 方便复制，并设为 readonly
                val_ent = ttk.Entry(row)
                val_ent.insert(0, v)
                val_ent.configure(state='readonly')
                val_ent.pack(side=tk.LEFT, fill=tk.X, expand=True)
                
        except Exception as e:
            messagebox.showerror("解密失败", f"无法解密数据: {e}")

    def _delete_selected(self):
        selection = self.tree.selection()
        if not selection:
            return
        
        if messagebox.askyesno("确认", "确定要删除选中的条目吗？"):
            for item_id in selection:
                self.db.delete_entry(item_id)
            self._refresh_list()

if __name__ == "__main__":
    app = App()
    app.mainloop()
