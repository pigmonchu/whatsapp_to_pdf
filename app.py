from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

from converter import ChatToPdfConverter
from models import ChatConversation


class WhatsAppToPDFApp:

    def __init__(self, converter: ChatToPdfConverter) -> None:
        self._converter = converter
        self._conversation: ChatConversation | None = None
        self._input_path: str | None = None
        self._build_ui()

    def run(self) -> None:
        self._root.mainloop()

    def _build_ui(self) -> None:
        self._root = tk.Tk()
        self._root.title("WhatsApp to PDF")
        self._root.geometry("520x320")
        self._root.resizable(False, False)

        main_frame = ttk.Frame(self._root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="WhatsApp to PDF",
            font=("Helvetica", 18, "bold"),
        )
        title_label.pack(pady=(0, 16))

        import_frame = ttk.Frame(main_frame)
        import_frame.pack(fill=tk.X, pady=4)

        self._import_button = ttk.Button(
            import_frame,
            text="📂 Importar chat",
            command=self._on_import,
        )
        self._import_button.pack(side=tk.LEFT)

        self._file_label = ttk.Label(
            import_frame,
            text="Ningún fichero seleccionado",
            foreground="gray",
        )
        self._file_label.pack(side=tk.LEFT, padx=(12, 0))

        owner_frame = ttk.Frame(main_frame)
        owner_frame.pack(fill=tk.X, pady=8)

        ttk.Label(owner_frame, text="Dueño del chat:").pack(side=tk.LEFT)

        self._owner_var = tk.StringVar()
        self._owner_combo = ttk.Combobox(
            owner_frame,
            textvariable=self._owner_var,
            state="disabled",
            width=30,
        )
        self._owner_combo.pack(side=tk.LEFT, padx=(12, 0))

        self._generate_button = ttk.Button(
            main_frame,
            text="📄 Generar PDF",
            command=self._on_generate,
            state="disabled",
        )
        self._generate_button.pack(pady=12)

        self._status_label = ttk.Label(
            main_frame,
            text="",
            foreground="gray",
            wraplength=460,
        )
        self._status_label.pack(pady=(8, 0))

    def _on_import(self) -> None:
        path = filedialog.askopenfilename(
            title="Seleccionar exportación de chat",
            filetypes=[("Ficheros de texto", "*.txt"), ("Todos", "*.*")],
        )
        if not path:
            return

        self._input_path = path
        filename = Path(path).name
        self._file_label.config(text=filename, foreground="black")

        try:
            self._conversation = self._converter.load(path)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el fichero:\n{e}")
            return

        if self._conversation.is_empty:
            self._set_status("⚠️ No se encontraron mensajes en el fichero.")
            return

        participants = list(self._conversation.participants)
        self._owner_combo["values"] = participants
        self._owner_combo.config(state="readonly")
        if participants:
            self._owner_combo.current(0)

        self._generate_button.config(state="normal")
        self._set_status(
            f"✅ {self._conversation.message_count} mensajes · "
            f"{len(participants)} participantes"
        )

    def _on_generate(self) -> None:
        owner = self._owner_var.get()
        if not owner:
            messagebox.showwarning("Aviso", "Selecciona el dueño del chat.")
            return

        output_path = filedialog.asksaveasfilename(
            title="Guardar PDF",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile="chat.pdf",
        )
        if not output_path:
            return

        try:
            self._set_status("⏳ Generando PDF...")
            self._root.update_idletasks()
            self._converter.convert(self._conversation, owner, output_path)
            self._set_status(f"✅ PDF guardado en: {output_path}")
            messagebox.showinfo("Listo", "PDF generado correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Error generando PDF:\n{e}")
            self._set_status(f"❌ Error: {e}")

    def _set_status(self, text: str) -> None:
        self._status_label.config(text=text)
