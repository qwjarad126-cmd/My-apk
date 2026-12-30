import os
import sqlite3
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window

Window.clearcolor = (0.94, 0.96, 0.98, 1)

conn = None
cursor = None

def init_db(db_path):
    global conn, cursor
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        buy_price REAL,
        sell_price REAL,
        quantity INTEGER,
        expiry TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        med_name TEXT,
        qty INTEGER,
        total REAL,
        profit REAL,
        date TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        desc TEXT,
        amount REAL,
        date TEXT
    )
    ''')
    conn.commit()

class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        title = Label(
            text="PHARMACY ACCOUNTING PRO",
            font_size='22sp',
            bold=True,
            color=(0.1, 0.3, 0.5, 1),
            size_hint=(1, 0.15)
        )
        layout.add_widget(title)

        buttons_info = [
            ("1. ADD / BUY MEDICINE", (0.15, 0.6, 0.4, 1), "add_med"),
            ("2. SELL MEDICINE (CASHIER)", (0.1, 0.5, 0.8, 1), "sell_med"),
            ("3. ADD EXPENSE", (0.85, 0.45, 0.1, 1), "add_exp"),
            ("4. INVENTORY LIST", (0.4, 0.4, 0.6, 1), "inventory"),
            ("5. PROFIT & LOSS REPORT", (0.2, 0.65, 0.3, 1), "report"),
        ]

        for text, color, screen_name in buttons_info:
            btn = Button(
                text=text,
                font_size='18sp',
                bold=True,
                background_normal='',
                background_color=color
            )
            btn.bind(on_press=lambda instance, s=screen_name: self.go_to(s))
            layout.add_widget(btn)

        self.add_widget(layout)

    def go_to(self, screen_name):
        self.manager.current = screen_name

class AddMedScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)

        layout.add_widget(Label(text="ADD / UPDATE MEDICINE", font_size='20sp', bold=True, color=(0,0,0,1), size_hint=(1, 0.1)))

        self.name_in = TextInput(hint_text="Medicine Name", multiline=False, font_size='16sp')
        self.buy_in = TextInput(hint_text="Buy Price", input_filter='float', multiline=False, font_size='16sp')
        self.sell_in = TextInput(hint_text="Sell Price", input_filter='float', multiline=False, font_size='16sp')
        self.qty_in = TextInput(hint_text="Quantity", input_filter='int', multiline=False, font_size='16sp')
        self.exp_in = TextInput(hint_text="Expiry Date (2027-05)", multiline=False, font_size='16sp')

        for widget in [self.name_in, self.buy_in, self.sell_in, self.qty_in, self.exp_in]:
            layout.add_widget(widget)

        self.status = Label(text="", color=(0, 0.5, 0, 1), font_size='15sp', size_hint=(1, 0.1))
        layout.add_widget(self.status)

        btn_save = Button(text="SAVE MEDICINE", background_normal='', background_color=(0.15, 0.6, 0.4, 1), font_size='18sp', bold=True)
        btn_save.bind(on_press=self.save_med)
        layout.add_widget(btn_save)

        btn_back = Button(text="BACK", background_normal='', background_color=(0.5, 0.5, 0.5, 1), font_size='16sp', size_hint=(1, 0.12))
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        layout.add_widget(btn_back)

        self.add_widget(layout)

    def save_med(self, instance):
        name = self.name_in.text.strip()
        if not name or not self.buy_in.text or not self.sell_in.text or not self.qty_in.text:
            self.status.color = (0.8, 0, 0, 1)
            self.status.text = "Please fill all required fields!"
            return

        buy_p = float(self.buy_in.text)
        sell_p = float(self.sell_in.text)
        qty = int(self.qty_in.text)
        exp = self.exp_in.text.strip()

        cursor.execute("SELECT quantity FROM medicines WHERE name = ?", (name,))
        row = cursor.fetchone()
        if row:
            new_qty = row[0] + qty
            cursor.execute("UPDATE medicines SET buy_price=?, sell_price=?, quantity=?, expiry=? WHERE name=?",
                           (buy_p, sell_p, new_qty, exp, name))
            self.status.text = f"Updated {name}! New Qty: {new_qty}"
        else:
            cursor.execute("INSERT INTO medicines (name, buy_price, sell_price, quantity, expiry) VALUES (?, ?, ?, ?, ?)",
                           (name, buy_p, sell_p, qty, exp))
            self.status.text = f"Saved {name} successfully!"

        conn.commit()
        self.status.color = (0, 0.6, 0, 1)
        self.name_in.text = self.buy_in.text = self.sell_in.text = self.qty_in.text = self.exp_in.text = ""

class SellMedScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=12)

        layout.add_widget(Label(text="SELL MEDICINE (CASHIER)", font_size='20sp', bold=True, color=(0,0,0,1), size_hint=(1, 0.1)))

        self.name_in = TextInput(hint_text="Medicine Name", multiline=False, font_size='16sp', size_hint=(1, 0.12))
        self.qty_in = TextInput(hint_text="Quantity Sold", input_filter='int', multiline=False, font_size='16sp', size_hint=(1, 0.12))

        layout.add_widget(self.name_in)
        layout.add_widget(self.qty_in)

        self.status = Label(text="", color=(0, 0.4, 0.8, 1), font_size='16sp', size_hint=(1, 0.2))
        layout.add_widget(self.status)

        btn_sell = Button(text="CONFIRM SALE", background_normal='', background_color=(0.1, 0.5, 0.8, 1), font_size='18sp', bold=True, size_hint=(1, 0.15))
        btn_sell.bind(on_press=self.process_sale)
        layout.add_widget(btn_sell)

        btn_back = Button(text="BACK", background_normal='', background_color=(0.5, 0.5, 0.5, 1), font_size='16sp', size_hint=(1, 0.12))
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        layout.add_widget(btn_back)

        self.add_widget(layout)

    def process_sale(self, instance):
        name = self.name_in.text.strip()
        if not name or not self.qty_in.text:
            self.status.color = (0.8, 0, 0, 1)
            self.status.text = "Enter medicine name and quantity!"
            return

        qty = int(self.qty_in.text)
        cursor.execute("SELECT buy_price, sell_price, quantity FROM medicines WHERE name = ?", (name,))
        med = cursor.fetchone()

        if not med:
            self.status.color = (0.8, 0, 0, 1)
            self.status.text = "Medicine not found in stock!"
            return

        buy_p, sell_p, current_qty = med
        if qty > current_qty:
            self.status.color = (0.8, 0, 0, 1)
            self.status.text = f"Not enough stock! Available: {current_qty}"
            return

        total = sell_p * qty
        profit = (sell_p - buy_p) * qty
        date_now = datetime.now().strftime("%Y-%m-%d %H:%M")

        cursor.execute("UPDATE medicines SET quantity = quantity - ? WHERE name = ?", (qty, name))
        cursor.execute("INSERT INTO sales (med_name, qty, total, profit, date) VALUES (?, ?, ?, ?, ?)",
                       (name, qty, total, profit, date_now))
        conn.commit()

        self.status.color = (0, 0.5, 0, 1)
        self.status.text = f"SOLD! Total: {total}\nNet Profit: {profit}"
        self.name_in.text = self.qty_in.text = ""
        class ExpenseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=12)

        layout.add_widget(Label(text="ADD EXPENSE", font_size='20sp', bold=True, color=(0,0,0,1), size_hint=(1, 0.1)))

        self.desc_in = TextInput(hint_text="Description (Electricity, Rent...)", multiline=False, font_size='16sp', size_hint=(1, 0.12))
        self.amount_in = TextInput(hint_text="Amount", input_filter='float', multiline=False, font_size='16sp', size_hint=(1, 0.12))

        layout.add_widget(self.desc_in)
        layout.add_widget(self.amount_in)

        self.status = Label(text="", color=(0, 0.5, 0, 1), font_size='16sp', size_hint=(1, 0.2))
        layout.add_widget(self.status)

        btn_save = Button(text="SAVE EXPENSE", background_normal='', background_color=(0.85, 0.45, 0.1, 1), font_size='18sp', bold=True, size_hint=(1, 0.15))
        btn_save.bind(on_press=self.save_exp)
        layout.add_widget(btn_save)

        btn_back = Button(text="BACK", background_normal='', background_color=(0.5, 0.5, 0.5, 1), font_size='16sp', size_hint=(1, 0.12))
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        layout.add_widget(btn_back)

        self.add_widget(layout)

    def save_exp(self, instance):
        desc = self.desc_in.text.strip()
        if not desc or not self.amount_in.text:
            self.status.color = (0.8, 0, 0, 1)
            self.status.text = "Fill description and amount!"
            return

        amount = float(self.amount_in.text)
        date_now = datetime.now().strftime("%Y-%m-%d %H:%M")
        cursor.execute("INSERT INTO expenses (desc, amount, date) VALUES (?, ?, ?)", (desc, amount, date_now))
        conn.commit()

        self.status.color = (0, 0.5, 0, 1)
        self.status.text = f"Expense saved: {amount}"
        self.desc_in.text = self.amount_in.text = ""

class InventoryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)

        layout.add_widget(Label(text="INVENTORY LIST", font_size='20sp', bold=True, color=(0,0,0,1), size_hint=(1, 0.1)))

        scroll = ScrollView(size_hint=(1, 0.78))
        self.list_layout = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        scroll.add_widget(self.list_layout)
        layout.add_widget(scroll)

        btn_back = Button(text="BACK", background_normal='', background_color=(0.5, 0.5, 0.5, 1), font_size='16sp', size_hint=(1, 0.12))
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        layout.add_widget(btn_back)

        self.add_widget(layout)

    def on_pre_enter(self):
        self.list_layout.clear_widgets()
        cursor.execute("SELECT name, buy_price, sell_price, quantity, expiry FROM medicines ORDER BY name ASC")
        rows = cursor.fetchall()

        if not rows:
            self.list_layout.add_widget(Label(text="No medicines in stock.", color=(0.3,0.3,0.3,1), size_hint_y=None, height=40))
            return

        for name, buy_p, sell_p, qty, exp in rows:
            info_text = f"{name} | Qty: {qty} | Sell: {sell_p} | Exp: {exp}"
            color = (0.8, 0, 0, 1) if qty <= 5 else (0.1, 0.2, 0.3, 1)
            lbl = Label(text=info_text, color=color, font_size='15sp', size_hint_y=None, height=40, halign='left')
            lbl.bind(size=lbl.setter('text_size'))
            self.list_layout.add_widget(lbl)

class ReportScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        layout.add_widget(Label(text="PROFIT & LOSS REPORT", font_size='20sp', bold=True, color=(0,0,0,1), size_hint=(1, 0.1)))

        self.report_lbl = Label(text="", font_size='18sp', color=(0.1, 0.2, 0.3, 1), size_hint=(1, 0.78), halign='center')
        layout.add_widget(self.report_lbl)

        btn_back = Button(text="BACK", background_normal='', background_color=(0.5, 0.5, 0.5, 1), font_size='16sp', size_hint=(1, 0.12))
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        layout.add_widget(btn_back)

        self.add_widget(layout)

    def on_pre_enter(self):
        cursor.execute("SELECT SUM(total), SUM(profit) FROM sales")
        sales_data = cursor.fetchone()
        total_sales = sales_data[0] if sales_data and sales_data[0] else 0.0
        gross_profit = sales_data[1] if sales_data and sales_data[1] else 0.0

        cursor.execute("SELECT SUM(amount) FROM expenses")
        exp_data = cursor.fetchone()
        total_expenses = exp_data[0] if exp_data and exp_data[0] else 0.0

        net_profit = gross_profit - total_expenses

        self.report_lbl.text = (
            f"Total Sales Revenue:\n{total_sales:.2f}\n\n"
            f"Gross Sales Profit:\n{gross_profit:.2f}\n\n"
            f"Total Expenses:\n{total_expenses:.2f}\n\n"
            f"--------------------------\n"
            f"NET PROFIT:\n{net_profit:.2f}"
        )

class PharmacyApp(App):
    def build(self):
        db_path = os.path.join(self.user_data_dir, 'pharmacy_pro.db')
        init_db(db_path)

        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(AddMedScreen(name='add_med'))
        sm.add_widget(SellMedScreen(name='sell_med'))
        sm.add_widget(ExpenseScreen(name='add_exp'))
        sm.add_widget(InventoryScreen(name='inventory'))
        sm.add_widget(ReportScreen(name='report'))
        return sm

    def on_stop(self):
        if conn:
            conn.close()

if __name__ == '__main__':
    PharmacyApp().run()
