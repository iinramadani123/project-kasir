import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
from datetime import datetime
import os

# =========================
# DATABASE SQLITE
# =========================
conn = sqlite3.connect("kasirmini.db")
cursor = conn.cursor()

# Tabel Produk
cursor.execute("""
CREATE TABLE IF NOT EXISTS produk (
    kode TEXT PRIMARY KEY,
    nama TEXT,
    harga INTEGER,
    stok INTEGER
)
""")

# Tabel Transaksi
cursor.execute("""
CREATE TABLE IF NOT EXISTS transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tanggal TEXT,
    nama_produk TEXT,
    jumlah INTEGER,
    subtotal INTEGER
)
""")

# Tabel User Login
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

# User default admin
cursor.execute("""
INSERT OR IGNORE INTO users
(username, password)
VALUES (?, ?)
""", (
    "iinwidia",
    "2025"
))

conn.commit()

# =========================
# CLASS PRODUK
# =========================
class Produk:
    def __init__(self, kode, nama, harga, stok, gambar):
        self.kode = kode
        self.nama = nama
        self.harga = harga
        self.stok = stok
        self.gambar = gambar

# =========================
# DATA PRODUK
# =========================
daftar_produk = [
    Produk("P01", "Indomie", 3000, 10, "images/indomie.png"),
    Produk("P02", "Teh Botol", 5000, 8, "images/teh_botol.png"),
    Produk("P03", "Sosis Kanzler", 12000, 5, "images/sosiskanzler.png"),
    Produk("P04", "Bear Brand", 15000, 10, "images/bear_brand.png"),
    Produk("P05", "Roti", 6000, 20, "images/roti.png"),
    Produk("P06", "Pop Mie", 7000, 11, "images/popmie.png"),
]

# =========================
# SIMPAN PRODUK KE DATABASE
# =========================
def simpan_produk_db():

    for p in daftar_produk:

        cursor.execute("""
        INSERT OR REPLACE INTO produk
        (kode, nama, harga, stok)
        VALUES (?, ?, ?, ?)
        """, (
            p.kode,
            p.nama,
            p.harga,
            p.stok
        ))

    conn.commit()

simpan_produk_db()

# =========================
# GUI UTAMA
# =========================
root = tk.Tk()
root.withdraw()

root.title("Kasir Minimarket Modern")
root.geometry("1200x650")
root.configure(bg="#ecf0f1")

# =========================
# VARIABLE GLOBAL
# =========================
keranjang = []
image_refs = {}
search_var = tk.StringVar()

# =========================
# STYLE
# =========================
def setup_style():

    style = ttk.Style()

    style.theme_use("clam")

    style.configure(
        "Treeview",
        background="#ffffff",
        foreground="black",
        rowheight=70,
        fieldbackground="#ffffff",
        font=("Segoe UI", 10)
    )

    style.configure(
        "Treeview.Heading",
        background="#2c3e50",
        foreground="white",
        font=("Segoe UI", 10, "bold")
    )

setup_style()

# =========================
# LOAD GAMBAR
# =========================
def load_image(path):

    try:

        if not os.path.exists(path):
            print("Gambar tidak ditemukan:", path)
            return None

        img = Image.open(path)

        img = img.resize((60, 60))

        return ImageTk.PhotoImage(img)

    except Exception as e:

        print("ERROR GAMBAR:", e)

        return None

# =========================
# UPDATE PRODUK
# =========================
def update_produk():

    global image_refs

    tree_produk.delete(*tree_produk.get_children())

    keyword = search_var.get().lower()

    for p in daftar_produk:

        if keyword not in p.nama.lower() and keyword not in p.kode.lower():
            continue

        img = load_image(p.gambar)

        if img:

            image_refs[p.kode] = img

            tree_produk.insert(
                "",
                "end",
                text="",
                image=img,
                values=(
                    p.kode,
                    p.nama,
                    f"Rp {p.harga:,}",
                    p.stok
                )
            )

        else:

            tree_produk.insert(
                "",
                "end",
                values=(
                    p.kode,
                    p.nama,
                    f"Rp {p.harga:,}",
                    p.stok
                )
            )

# =========================
# UPDATE KERANJANG
# =========================
def update_keranjang():

    tree_keranjang.delete(*tree_keranjang.get_children())

    total = 0

    for item in keranjang:

        nama = item[0]
        jumlah = item[1]
        subtotal = item[2]

        tree_keranjang.insert(
            "",
            "end",
            values=(
                nama,
                jumlah,
                f"Rp {subtotal:,}"
            )
        )

        total += subtotal

    label_total.config(
        text=f"Rp {total:,}"
    )

# =========================
# TAMBAH KE KERANJANG
# =========================
def tambah_ke_keranjang():

    selected = tree_produk.focus()

    if not selected:

        messagebox.showwarning(
            "Peringatan",
            "Pilih produk terlebih dahulu!"
        )

        return

    try:

        jumlah = int(entry_jumlah.get())

        if jumlah <= 0:

            messagebox.showerror(
                "Error",
                "Jumlah harus lebih dari 0!"
            )

            return

    except:

        messagebox.showerror(
            "Error",
            "Masukkan jumlah yang valid!"
        )

        return

    data = tree_produk.item(selected)

    kode = data["values"][0]

    for p in daftar_produk:

        if p.kode == kode:

            if p.stok >= jumlah:

                p.stok -= jumlah

                subtotal = p.harga * jumlah

                keranjang.append(
                    (p.nama, jumlah, subtotal)
                )

                tanggal = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                cursor.execute("""
                INSERT INTO transaksi
                (tanggal, nama_produk, jumlah, subtotal)
                VALUES (?, ?, ?, ?)
                """, (
                    tanggal,
                    p.nama,
                    jumlah,
                    subtotal
                ))

                conn.commit()

                update_keranjang()
                update_produk()

                entry_jumlah.delete(0, tk.END)

                messagebox.showinfo(
                    "Berhasil",
                    "Produk berhasil ditambahkan!"
                )

            else:

                messagebox.showerror(
                    "Error",
                    "Stok tidak cukup!"
                )

# =========================
# CETAK STRUK
# =========================
def cetak_struk():

    if len(keranjang) == 0:

        messagebox.showwarning(
            "Peringatan",
            "Keranjang masih kosong!"
        )

        return

    teks = "=== STRUK BELANJA ===\n\n"

    total = 0

    for item in keranjang:

        teks += (
            f"{item[0]} x{item[1]}"
            f" = Rp {item[2]:,}\n"
        )

        total += item[2]

    teks += f"\nTOTAL : Rp {total:,}"

    messagebox.showinfo(
        "Struk Belanja",
        teks
    )

# =========================
# LIHAT TRANSAKSI
# =========================
def lihat_transaksi():

    win = tk.Toplevel(root)

    win.title("Data Transaksi")
    win.geometry("1000x750")
    win.configure(bg="white")

    frame = tk.Frame(
        win,
        bg="white"
    )

    frame.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    # Scrollbar
    scroll_y = tk.Scrollbar(
        frame,
        orient="vertical"
    )

    scroll_y.pack(
        side="right",
        fill="y"
    )

    scroll_x = tk.Scrollbar(
        frame,
        orient="horizontal"
    )

    scroll_x.pack(
        side="bottom",
        fill="x"
    )

    # Treeview
    tree = ttk.Treeview(
        frame,
        columns=(
            "ID",
            "Tanggal",
            "Produk",
            "Jumlah",
            "Subtotal"
        ),
        show="headings",
        yscrollcommand=scroll_y.set,
        xscrollcommand=scroll_x.set
    )

    scroll_y.config(
        command=tree.yview
    )

    scroll_x.config(
        command=tree.xview
    )

    # Heading
    tree.heading("ID", text="ID")
    tree.heading("Tanggal", text="Tanggal")
    tree.heading("Produk", text="Produk")
    tree.heading("Jumlah", text="Jumlah")
    tree.heading("Subtotal", text="Subtotal")

    # Kolom
    tree.column("ID", width=50, anchor="center")
    tree.column("Tanggal", width=180, anchor="center")
    tree.column("Produk", width=180, anchor="center")
    tree.column("Jumlah", width=100, anchor="center")
    tree.column("Subtotal", width=150, anchor="center")

    tree.pack(
        fill="both",
        expand=True
    )

    # Ambil data database
    cursor.execute("""
    SELECT * FROM transaksi
    ORDER BY id DESC
    """)

    hasil = cursor.fetchall()

    for row in hasil:

        tree.insert(
            "",
            "end",
            values=(
                row[0],
                row[1],
                row[2],
                row[3],
                f"Rp {row[4]:,}"
            )
        )
# =========================
# LOGIN
# =========================
def cek_login():

    username = entry_username.get()
    password = entry_password.get()

    cursor.execute("""
    SELECT * FROM users
    WHERE username=? AND password=?
    """, (username, password))

    hasil = cursor.fetchone()

    if hasil:

        login_window.destroy()
        root.deiconify()

    else:

        messagebox.showerror(
            "Login Gagal",
            "Username atau password salah!"
        )

# =========================
# WINDOW LOGIN
# =========================
login_window = tk.Toplevel()

login_window.title("Login Kasir")
login_window.geometry("600x450")
login_window.configure(bg="#ecf0f1")
login_window.resizable(False, False)

# Frame Tengah
frame_login = tk.Frame(
    login_window,
    bg="white",
    bd=2,
    relief="solid"
)

frame_login.place(
    relx=0.5,
    rely=0.5,
    anchor="center",
    width=400,
    height=320
)

# Judul
tk.Label(
    frame_login,
    text="LOGIN KASIR",
    bg="white",
    fg="#2c3e50",
    font=("Segoe UI", 24, "bold")
).pack(pady=20)

# Username
tk.Label(
    frame_login,
    text="Username",
    bg="white",
    font=("Segoe UI", 12)
).pack(pady=5)

entry_username = tk.Entry(
    frame_login,
    font=("Segoe UI", 14),
    width=25
)

entry_username.pack(pady=5)

# Password
tk.Label(
    frame_login,
    text="Password",
    bg="white",
    font=("Segoe UI", 12)
).pack(pady=5)

entry_password = tk.Entry(
    frame_login,
    show="*",
    font=("Segoe UI", 14),
    width=25
)

entry_password.pack(pady=5)

# Tombol Login
btn_login = tk.Button(
    frame_login,
    text="LOGIN",
    bg="#27ae60",
    fg="white",
    font=("Segoe UI", 12, "bold"),
    width=20,
    height=2,
    command=cek_login
)

btn_login.pack(pady=25)

# =========================
# HEADER
# =========================
header = tk.Label(
    root,
    text="KASIR MINIMARKET MODERN",
    bg="#2c3e50",
    fg="white",
    font=("Segoe UI", 18, "bold"),
    pady=12
)

header.pack(fill="x")

# =========================
# SEARCH
# =========================
frame_search = tk.Frame(
    root,
    bg="#ecf0f1"
)

frame_search.pack(pady=10)

tk.Label(
    frame_search,
    text="Cari Produk :",
    bg="#ecf0f1",
    font=("Segoe UI", 10, "bold")
).pack(
    side="left",
    padx=5
)

entry_search = tk.Entry(
    frame_search,
    textvariable=search_var,
    font=("Segoe UI", 10),
    width=30
)

entry_search.pack(
    side="left",
    padx=5
)

btn_search = tk.Button(
    frame_search,
    text="Cari",
    bg="#f39c12",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    command=update_produk
)

btn_search.pack(
    side="left",
    padx=5
)

btn_refresh = tk.Button(
    frame_search,
    text="Refresh",
    bg="#3498db",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    command=lambda: [
        search_var.set(""),
        update_produk()
    ]
)

btn_refresh.pack(
    side="left",
    padx=5
)

# =========================
# MAIN FRAME
# =========================
main_frame = tk.Frame(
    root,
    bg="#ecf0f1"
)

main_frame.pack(
    fill="x",
    expand=False,
    padx=10,
    pady=5
)
# main_frame.pack_propagate(False)
# =========================
# FRAME PRODUK
# =========================
frame_produk = tk.LabelFrame(
    main_frame,
    text="Daftar Produk",
    bg="white",
    font=("Segoe UI", 10, "bold")
)

frame_produk.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

frame_tree_produk = tk.Frame(frame_produk)

frame_tree_produk.pack(
    fill="both",
    expand=True
)

scroll_produk = tk.Scrollbar(
    frame_tree_produk,
    orient="vertical"
)

scroll_produk.pack(
    side="right",
    fill="y"
)

tree_produk = ttk.Treeview(
    frame_tree_produk,
    columns=(
        "Kode",
        "Nama",
        "Harga",
        "Stok"
    ),
    show="tree headings",
    height=5,
    yscrollcommand=scroll_produk.set
)

scroll_produk.config(
    command=tree_produk.yview
)

tree_produk.pack(
    side="left",
    fill="both",
    expand=True
)

tree_produk.heading(
    "#0",
    text="Gambar"
)

tree_produk.column(
    "#0",
    width=120
)

for col in (
    "Kode",
    "Nama",
    "Harga",
    "Stok"
):

    tree_produk.heading(
        col,
        text=col
    )

    tree_produk.column(
        col,
        anchor="center"
    )

# =========================
# FRAME KERANJANG
# =========================
frame_keranjang = tk.LabelFrame(
    main_frame,
    text="Keranjang",
    bg="white",
    font=("Segoe UI", 10, "bold")
)

frame_keranjang.pack(
    side="right",
    fill="both",
    expand=True,
    padx=5
)

# =========================
# TREE KERANJANG
# =========================
frame_tree_keranjang = tk.Frame(
    frame_keranjang,
    bg="white",
    height=200
)

frame_tree_keranjang.pack(
    fill="both",
    expand=True,
    padx=5,
    pady=5
)

frame_tree_keranjang.pack_propagate(False)

scroll_keranjang = tk.Scrollbar(
    frame_tree_keranjang,
    orient="vertical"
)

scroll_keranjang.pack(
    side="right",
    fill="y"
)

tree_keranjang = ttk.Treeview(
    frame_tree_keranjang,
    columns=(
        "Nama",
        "Jumlah",
        "Subtotal"
    ),
    show="headings",
    height=5,
    yscrollcommand=scroll_keranjang.set
)

scroll_keranjang.config(
    command=tree_keranjang.yview
)

tree_keranjang.pack(
    side="left",
    fill="both",
    expand=True
)

for col in (
    "Nama",
    "Jumlah",
    "Subtotal"
):

    tree_keranjang.heading(
        col,
        text=col
    )

    tree_keranjang.column(
        col,
        anchor="center"
    )

# =========================
# TOTAL
# =========================
frame_total = tk.Frame(
    frame_keranjang,
    bg="#2c3e50",
    height=60
)

frame_total.pack(
    fill="x",
    side="bottom"
)

frame_total.pack_propagate(False)

tk.Label(
    frame_total,
    text="TOTAL BELANJA",
    bg="#2c3e50",
    fg="white",
    font=("Segoe UI", 12, "bold")
).pack(
    side="left",
    padx=15,
    pady=10
)

label_total = tk.Label(
    frame_total,
    text="Rp 0",
    bg="#2c3e50",
    fg="#f1c40f",
    font=("Segoe UI", 16, "bold")
)

label_total.pack(
    side="right",
    padx=15
)

# =========================
# INPUT
# =========================
frame_input = tk.Frame(
    root,
    bg="#ecf0f1",
    height=80
)

frame_input.pack(
    side="bottom",
    fill="x",
    pady=10
)
frame_input.lift()

tk.Label(
    frame_input,
    text="Jumlah:",
    bg="#ecf0f1",
    font=("Segoe UI", 10)
).grid(
    row=0,
    column=0
)

entry_jumlah = tk.Entry(
    frame_input,
    font=("Segoe UI", 10),
    width=10
)

entry_jumlah.grid(
    row=0,
    column=1,
    padx=5
)

# Tombol Tambah
btn_tambah = tk.Button(
    frame_input,
    text="Tambah",
    bg="#27ae60",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    padx=10,
    command=tambah_ke_keranjang
)

btn_tambah.grid(
    row=0,
    column=2,
    padx=5
)

# Tombol Struk
btn_struk = tk.Button(
    frame_input,
    text="Cetak Struk",
    bg="#2980b9",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    padx=10,
    command=cetak_struk
)

btn_struk.grid(
    row=0,
    column=3,
    padx=5
)

# Tombol Data
btn_data = tk.Button(
    frame_input,
    text="Data Pesanan",
    bg="#8e44ad",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    padx=10,
    command=lihat_transaksi
)

btn_data.grid(
    row=0,
    column=4,
    padx=5
)

# =========================
# LOAD PRODUK
# =========================
update_produk()

# =========================
# RUN PROGRAM
# =========================
root.mainloop()

# =========================
# TUTUP DATABASE
# =========================
conn.close()