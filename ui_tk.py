#!/usr/bin/env python3
# yeh tkinter-based UI fallback hai — agar PySimpleGUI problematic ho to yeh use karo
# core logic unchanged — yeh CLI (`cli.py`) ko subprocess se call karta hai

import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON = os.path.join(BASE_DIR, "venv", "bin", "python3")
CLI = os.path.join(BASE_DIR, "cli.py")

class TradingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Binance Futures Testnet — GUI (tkinter)")
        self.geometry("780x560")

        # form frame
        frm = ttk.Frame(self)
        frm.pack(side=tk.TOP, fill=tk.X, padx=12, pady=8)

        ttk.Label(frm, text="Symbol:").grid(column=0, row=0, sticky=tk.W)
        self.symbol_var = tk.StringVar(value="BTCUSDT")
        ttk.Entry(frm, textvariable=self.symbol_var, width=12).grid(column=1, row=0, sticky=tk.W)

        ttk.Label(frm, text="Side:").grid(column=2, row=0, sticky=tk.W, padx=(12,0))
        self.side_var = tk.StringVar(value="BUY")
        ttk.OptionMenu(frm, self.side_var, "BUY", "BUY", "SELL").grid(column=3, row=0, sticky=tk.W)

        ttk.Label(frm, text="Type:").grid(column=4, row=0, sticky=tk.W, padx=(12,0))
        self.type_var = tk.StringVar(value="MARKET")
        ttk.OptionMenu(frm, self.type_var, "MARKET", "MARKET", "LIMIT", command=self._on_type_change).grid(column=5, row=0, sticky=tk.W)

        ttk.Label(frm, text="Quantity:").grid(column=0, row=1, sticky=tk.W, pady=(8,0))
        self.qty_var = tk.StringVar(value="0.01")
        ttk.Entry(frm, textvariable=self.qty_var, width=12).grid(column=1, row=1, sticky=tk.W)

        ttk.Label(frm, text="Price (LIMIT only):").grid(column=2, row=1, sticky=tk.W, padx=(12,0))
        self.price_var = tk.StringVar(value="")
        self.price_entry = ttk.Entry(frm, textvariable=self.price_var, width=14)
        self.price_entry.grid(column=3, row=1, sticky=tk.W)

        self.place_btn = ttk.Button(frm, text="Place Order", command=self._on_place)
        self.place_btn.grid(column=5, row=1, sticky=tk.E, padx=(12,0))

        # output area
        self.output = scrolledtext.ScrolledText(self, wrap=tk.WORD, height=24)
        self.output.pack(fill=tk.BOTH, expand=True, padx=12, pady=(8,12))

        # check for python & cli
        if not os.path.isfile(PYTHON):
            messagebox.showerror("Missing venv", "Virtual environment python not found.\n\nRun:\npython3 -m venv venv\nvenv/bin/pip install -r requirements.txt")
            self.destroy()
            return
        if not os.path.isfile(CLI):
            messagebox.showerror("Missing cli.py", f"cli.py not found at {CLI}")
            self.destroy()
            return

        self._on_type_change(self.type_var.get())

    def _on_type_change(self, v):
        if v == "LIMIT":
            self.price_entry.configure(state="normal")
        else:
            self.price_entry.configure(state="disabled")
            self.price_var.set("")

    def _append_output(self, text: str):
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    def _run_cli_thread(self, args):
        try:
            proc = subprocess.Popen(args, cwd=BASE_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        except Exception as e:
            self._append_output(f"[✗] Failed to start process: {e}")
            return

        # stream output
        for line in proc.stdout:
            self._append_output(line.rstrip())
        proc.wait()
        if proc.returncode == 0:
            messagebox.showinfo("Success", "[✓] Order placed successfully")
        else:
            messagebox.showerror("Failed", f"[✗] Order failed (exit code: {proc.returncode})")

    def _on_place(self):
        sym = self.symbol_var.get().strip()
        side = self.side_var.get().strip()
        otype = self.type_var.get().strip()
        qty = self.qty_var.get().strip()
        price = self.price_var.get().strip()

        if not sym or not side or not otype or not qty:
            messagebox.showerror("Input Error", "Required fields missing")
            return
        if otype == "LIMIT" and not price:
            messagebox.showerror("Input Error", "Price required for LIMIT orders")
            return

        args = [PYTHON, CLI, "--symbol", sym.upper(), "--side", side, "--type", otype, "--quantity", qty]
        if otype == "LIMIT":
            args += ["--price", price]

        self.output.delete(1.0, tk.END)
        self._append_output("Placing order...\n")
        t = threading.Thread(target=self._run_cli_thread, args=(args,), daemon=True)
        t.start()


if __name__ == "__main__":
    app = TradingApp()
    app.mainloop()
