import os
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PyPDF2 import PdfMerger, PdfReader, PdfWriter

# ---------- THEME SETTINGS ----------
BG_MAIN = "#f4f6fb"
BG_CARD = "#ffffff"
ACCENT = "#2563eb"   # blue
ACCENT_SECONDARY = "#16a34a"  # green
TEXT_PRIMARY = "#111827"
TEXT_SECONDARY = "#6b7280"

pdf_files = []

# ---------- BACKEND LOGIC ----------

def merge_pdfs_gui():
    if not pdf_files:
        messagebox.showerror("Error", "No PDF files selected.")
        return

    output_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save merged PDF as"
    )

    if not output_path:
        return  # user cancelled

    merger = PdfMerger()

    try:
        for pdf in pdf_files:
            if not os.path.exists(pdf):
                messagebox.showerror("Error", f"File not found:\n{pdf}")
                merger.close()
                return

            if os.path.getsize(pdf) == 0:
                messagebox.showerror("Error", f"Empty file:\n{pdf}")
                merger.close()
                return

            merger.append(pdf)

        merger.write(output_path)
        merger.close()
        messagebox.showinfo("Success", f"Merged PDF saved as:\n{output_path}")
    except Exception as e:
        merger.close()
        messagebox.showerror("Error", f"Something went wrong:\n{e}")

def split_pdf_gui():
    input_pdf = filedialog.askopenfilename(
        title="Select PDF to split",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not input_pdf:
        return

    if not os.path.exists(input_pdf) or os.path.getsize(input_pdf) == 0:
        messagebox.showerror("Error", "Selected file is missing or empty.")
        return

    out_dir = filedialog.askdirectory(
        title="Select folder to save split pages"
    )
    if not out_dir:
        return

    try:
        reader = PdfReader(input_pdf)
    except Exception as e:
        messagebox.showerror("Error", f"Cannot open PDF:\n{e}")
        return

    num_pages = len(reader.pages)
    if num_pages == 0:
        messagebox.showerror("Error", "This PDF has no pages.")
        return

    base_name = os.path.splitext(os.path.basename(input_pdf))[0]

    for i in range(num_pages):
        writer = PdfWriter()
        writer.add_page(reader.pages[i])
        out_name = f"{base_name}_page_{i+1}.pdf"
        out_path = os.path.join(out_dir, out_name)
        with open(out_path, "wb") as f:
            writer.write(f)

    messagebox.showinfo(
        "Success",
        f"Split complete!\n{num_pages} files saved in:\n{out_dir}"
    )

def extract_range_gui():
    input_pdf = filedialog.askopenfilename(
        title="Select PDF to extract from",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not input_pdf:
        return

    if not os.path.exists(input_pdf) or os.path.getsize(input_pdf) == 0:
        messagebox.showerror("Error", "Selected file is missing or empty.")
        return

    try:
        reader = PdfReader(input_pdf)
    except Exception as e:
        messagebox.showerror("Error", f"Cannot open PDF:\n{e}")
        return

    num_pages = len(reader.pages)
    if num_pages == 0:
        messagebox.showerror("Error", "This PDF has no pages.")
        return

    start_page = simpledialog.askinteger(
        "Start Page",
        f"Enter start page (1 - {num_pages}):",
        minvalue=1,
        maxvalue=num_pages
    )
    if start_page is None:
        return

    end_page = simpledialog.askinteger(
        "End Page",
        f"Enter end page (>= {start_page}, <= {num_pages}):",
        minvalue=start_page,
        maxvalue=num_pages
    )
    if end_page is None:
        return

    output_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save extracted pages as"
    )
    if not output_path:
        return

    writer = PdfWriter()
    for i in range(start_page - 1, end_page):
        writer.add_page(reader.pages[i])

    try:
        with open(output_path, "wb") as f:
            writer.write(f)
        messagebox.showinfo(
            "Success",
            f"Saved pages {start_page}-{end_page} as:\n{output_path}"
        )
    except Exception as e:
        messagebox.showerror("Error", f"Cannot save PDF:\n{e}")

def insert_pages_gui():
    base_pdf = filedialog.askopenfilename(
        title="Select BASE PDF (where pages will be inserted)",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not base_pdf:
        return

    if not os.path.exists(base_pdf) or os.path.getsize(base_pdf) == 0:
        messagebox.showerror("Error", "Base PDF is missing or empty.")
        return

    insert_pdf = filedialog.askopenfilename(
        title="Select PDF to insert",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not insert_pdf:
        return

    if not os.path.exists(insert_pdf) or os.path.getsize(insert_pdf) == 0:
        messagebox.showerror("Error", "Insert PDF is missing or empty.")
        return

    try:
        base_reader = PdfReader(base_pdf)
        insert_reader = PdfReader(insert_pdf)
    except Exception as e:
        messagebox.showerror("Error", f"Cannot open PDF(s):\n{e}")
        return

    base_pages = len(base_reader.pages)
    insert_pages = len(insert_reader.pages)

    if base_pages == 0 or insert_pages == 0:
        messagebox.showerror("Error", "One of the PDFs has no pages.")
        return

    pos = simpledialog.askinteger(
        "Insert Position",
        f"Base PDF has {base_pages} pages.\n\n"
        "Enter position where to insert new pages:\n"
        "1  = before first page (TOP)\n"
        f"{base_pages + 1} = after last page (BOTTOM)\n"
        f"Any number between 1 and {base_pages + 1} = middle.",
        minvalue=1,
        maxvalue=base_pages + 1
    )
    if pos is None:
        return

    insert_at = pos - 1

    output_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save new PDF as"
    )
    if not output_path:
        return

    writer = PdfWriter()

    for i in range(insert_at):
        writer.add_page(base_reader.pages[i])

    for j in range(insert_pages):
        writer.add_page(insert_reader.pages[j])

    for i in range(insert_at, base_pages):
        writer.add_page(base_reader.pages[i])

    try:
        with open(output_path, "wb") as f:
            writer.write(f)
        messagebox.showinfo(
            "Success",
            f"Inserted {insert_pages} page(s) into base PDF.\nSaved as:\n{output_path}"
        )
    except Exception as e:
        messagebox.showerror("Error", f"Cannot save PDF:\n{e}")

# ---------- GUI HELPERS ----------

def update_status():
    count = len(pdf_files)
    if count == 0:
        status_var.set("No files selected")
    elif count == 1:
        status_var.set("1 file selected")
    else:
        status_var.set(f"{count} files selected")

def add_files():
    files = filedialog.askopenfilenames(
        title="Select PDF files",
        filetypes=[("PDF Files", "*.pdf")]
    )
    added = 0
    for f in files:
        if f not in pdf_files:
            pdf_files.append(f)
            listbox.insert(tk.END, f)
            added += 1
    if added > 0:
        update_status()

def clear_files():
    pdf_files.clear()
    listbox.delete(0, tk.END)
    update_status()

def show_about():
    messagebox.showinfo(
        "About",
        "V-PDF Toolkit\n\nFeatures:\n- Merge PDFs\n- Split into pages\n- Extract page range\n- Insert pages (top / middle / bottom)\n\nCreated by Vikesh."
    )

def center_window(win):
    win.update_idletasks()
    w = win.winfo_width()
    h = win.winfo_height()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = int((sw - w) / 2)
    y = int((sh - h) / 2.5)
    win.geometry(f"{w}x{h}+{x}+{y}")

# ---------- GUI SETUP ----------

root = tk.Tk()
root.title("V-PDF Toolkit - by Vikesh")
root.configure(bg=BG_MAIN)

# Base size
root.geometry("820x520")
root.minsize(750, 480)

# Top Title
title_frame = tk.Frame(root, bg=BG_MAIN)
title_frame.pack(fill=tk.X, pady=(10, 0))

title_label = tk.Label(
    title_frame,
    text="V-PDF Toolkit",
    font=("Helvetica", 18, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_MAIN
)
title_label.pack(side=tk.LEFT, padx=(20, 10))

subtitle_label = tk.Label(
    title_frame,
    text="Merge · Split · Extract · Insert",
    font=("Helvetica", 11),
    fg=TEXT_SECONDARY,
    bg=BG_MAIN
)
subtitle_label.pack(side=tk.LEFT)

about_btn = tk.Button(
    title_frame,
    text="About",
    command=show_about,
    bg="#e5e7eb",
    fg=TEXT_PRIMARY,
    bd=0,
    padx=10,
    pady=3
)
about_btn.pack(side=tk.RIGHT, padx=20)

# Main card
card = tk.Frame(root, bg=BG_CARD, bd=0, highlightthickness=1, highlightbackground="#e5e7eb")
card.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

# Left side - file list
left_frame = tk.Frame(card, bg=BG_CARD)
left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

list_label = tk.Label(
    left_frame,
    text="Selected PDF Files",
    font=("Helvetica", 11, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD
)
list_label.pack(anchor="w")

frame_list = tk.Frame(left_frame, bg=BG_CARD)
frame_list.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

scrollbar = tk.Scrollbar(frame_list)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

listbox = tk.Listbox(
    frame_list,
    selectmode=tk.BROWSE,
    yscrollcommand=scrollbar.set,
    height=12,
    bd=0,
    highlightthickness=1,
    highlightbackground="#e5e7eb",
    relief=tk.FLAT
)
listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scrollbar.config(command=listbox.yview)

# Right side - actions
right_frame = tk.Frame(card, bg=BG_CARD)
right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)

section_label = tk.Label(
    right_frame,
    text="Actions",
    font=("Helvetica", 11, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD
)
section_label.grid(row=0, column=0, columnspan=2, pady=(0, 8))

btn_style = {"width": 18, "padx": 5, "pady": 4, "bd": 0, "relief": tk.FLAT}

btn_add = tk.Button(
    right_frame,
    text="Add PDF Files",
    command=add_files,
    bg=ACCENT,
    fg="white",
    **btn_style
)
btn_add.grid(row=1, column=0, columnspan=2, pady=4)

btn_clear = tk.Button(
    right_frame,
    text="Clear List",
    command=clear_files,
    bg="#e5e7eb",
    fg=TEXT_PRIMARY,
    **btn_style
)
btn_clear.grid(row=2, column=0, columnspan=2, pady=4)

btn_merge = tk.Button(
    right_frame,
    text="Merge & Save",
    command=merge_pdfs_gui,
    bg=ACCENT_SECONDARY,
    fg="white",
    **btn_style
)
btn_merge.grid(row=3, column=0, columnspan=2, pady=6)

btn_split = tk.Button(
    right_frame,
    text="Split PDF",
    command=split_pdf_gui,
    bg="#f97316",
    fg="white",
    **btn_style
)
btn_split.grid(row=4, column=0, columnspan=2, pady=4)

btn_extract = tk.Button(
    right_frame,
    text="Extract Range",
    command=extract_range_gui,
    bg="#0ea5e9",
    fg="white",
    **btn_style
)
btn_extract.grid(row=5, column=0, columnspan=2, pady=4)

btn_insert = tk.Button(
    right_frame,
    text="Insert Pages",
    command=insert_pages_gui,
    bg="#a855f7",
    fg="white",
    **btn_style
)
btn_insert.grid(row=6, column=0, columnspan=2, pady=4)

# Status bar
status_var = tk.StringVar()
status_label = tk.Label(
    root,
    textvariable=status_var,
    anchor="w",
    fg=TEXT_SECONDARY,
    bg=BG_MAIN,
    font=("Helvetica", 10)
)
status_label.pack(fill=tk.X, padx=22, pady=(0, 6))
update_status()

# Footer
footer = tk.Label(
    root,
    text="Made by Vikesh · V-PDF Toolkit",
    fg=TEXT_SECONDARY,
    bg=BG_MAIN,
    font=("Helvetica", 9)
)
footer.pack(side=tk.BOTTOM, pady=(0, 4))

center_window(root)
root.mainloop()

