"""
Modern GUI for Personal Finance Budget Manager
Features: Material-inspired design, responsive layout, error handling, and user feedback
"""

import tkinter as tk
from tkinter import ttk, messagebox
from Budget import BudgetManager


class ModernStyle:
    PRIMARY = "#000000"          # Black
    PRIMARY_DARK = "#000000"     # Black
    SECONDARY = "#000000"        # Black
    ERROR = "#000000"            # Black
    WARNING = "#000000"          # Black
    SURFACE = "#FFFFFF"          # White
    BACKGROUND = "#FFFFFF"       # White
    TEXT_PRIMARY = "#000000"     # Black
    TEXT_SECONDARY = "#000000"   # Black

    FONT_LARGE = ("Segoe UI", 24, "bold")
    FONT_MEDIUM = ("Segoe UI", 14)
    FONT_SMALL = ("Segoe UI", 12)
    FONT_TITLE = ("Segoe UI", 18, "bold")


class StatusBar(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=ModernStyle.SURFACE, height=30)
        self.pack_propagate(False)
        self.label = tk.Label(self, text="Ready", bg=ModernStyle.SURFACE, fg=ModernStyle.TEXT_SECONDARY, font=ModernStyle.FONT_SMALL, anchor="w")
        self.label.pack(side="left", padx=10, fill="x", expand=True)

    def set_status(self, message, status_type="info"):
        self.label.config(text=message)
        self.after(3000, lambda: self.label.config(text="Ready"))


class ModernButton(tk.Button):
    def __init__(self, parent, text="", command=None, style="primary", **kwargs):
        colors = {
            "primary": (ModernStyle.PRIMARY, "white"),
            "secondary": (ModernStyle.SURFACE, ModernStyle.TEXT_PRIMARY),
            "success": (ModernStyle.SECONDARY, "white"),
            "danger": (ModernStyle.ERROR, "white")
        }
        bg, fg = colors.get(style, colors["primary"])
        super().__init__(parent, text=text, command=command, font=ModernStyle.FONT_MEDIUM, bg=bg, fg=fg, relief="flat", padx=20, pady=10, cursor="hand2", **kwargs)


class InputDialog:

    def __init__(self, parent, title="Input", prompt="Enter value:", default=""):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x200")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=ModernStyle.SURFACE)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (200 // 2)
        self.dialog.geometry(f"400x200+{x}+{y}")

        # Content
        main_frame = tk.Frame(self.dialog, bg=ModernStyle.SURFACE)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Prompt label
        tk.Label(
            main_frame,
            text=prompt,
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=ModernStyle.FONT_MEDIUM
        ).pack(pady=(0, 10))

        # Entry
        self.entry_var = tk.StringVar(value=default)
        self.entry = tk.Entry(
            main_frame,
            textvariable=self.entry_var,
            font=ModernStyle.FONT_MEDIUM,
            relief="solid",
            bd=1
        )
        self.entry.pack(fill="x", pady=(0, 20))
        self.entry.focus()

        # Buttons
        button_frame = tk.Frame(main_frame, bg=ModernStyle.SURFACE)
        button_frame.pack(fill="x")

        ModernButton(
            button_frame,
            text="Cancel",
            command=self._cancel,
            style="secondary"
        ).pack(side="right", padx=(10, 0))

        ModernButton(
            button_frame,
            text="OK",
            command=self._ok
        ).pack(side="right")

        # Key bindings
        self.dialog.bind("<Return>", lambda e: self._ok())
        self.dialog.bind("<Escape>", lambda e: self._cancel())

    def _ok(self):
        self.result = self.entry_var.get()
        self.dialog.destroy()

    def _cancel(self):
        self.result = None
        self.dialog.destroy()

    def show(self):
        self.dialog.wait_window()
        return self.result


class CreatePresetDialog:
    """Dialog for creating a new preset with multiple category/percentage entries."""

    def __init__(self, parent):
        self.result = None
        self.category_entries = []

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Create New Preset")
        self.dialog.geometry("500x500")
        self.dialog.resizable(False, True)
        self.dialog.configure(bg=ModernStyle.SURFACE)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f"500x500+{x}+{y}")

        self._create_widgets()

    def _create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.dialog, bg=ModernStyle.SURFACE)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Preset name section
        tk.Label(
            main_frame,
            text="Preset Name:",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=ModernStyle.FONT_MEDIUM
        ).pack(anchor="w")

        self.name_var = tk.StringVar()
        self.name_entry = tk.Entry(
            main_frame,
            textvariable=self.name_var,
            font=ModernStyle.FONT_MEDIUM,
            relief="solid",
            bd=1
        )
        self.name_entry.pack(fill="x", pady=(5, 15))
        self.name_entry.focus()

        # Categories section header
        header_frame = tk.Frame(main_frame, bg=ModernStyle.SURFACE)
        header_frame.pack(fill="x", pady=(0, 10))

        tk.Label(
            header_frame,
            text="Categories & Allocations",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=ModernStyle.FONT_MEDIUM
        ).pack(side="left")

        # Total percentage label
        self.total_label = tk.Label(
            header_frame,
            text="Total: 0%",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_SECONDARY,
            font=ModernStyle.FONT_MEDIUM
        )
        self.total_label.pack(side="right")

        # Scrollable frame for categories
        canvas_frame = tk.Frame(main_frame, bg=ModernStyle.SURFACE, relief="solid", bd=1)
        canvas_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.canvas = tk.Canvas(canvas_frame, bg=ModernStyle.SURFACE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=ModernStyle.SURFACE)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add category button
        add_btn_frame = tk.Frame(main_frame, bg=ModernStyle.SURFACE)
        add_btn_frame.pack(fill="x", pady=(0, 15))

        tk.Button(
            add_btn_frame,
            text="+ Add Category",
            command=self._add_category_row,
            bg=ModernStyle.PRIMARY,
            fg="white",
            font=ModernStyle.FONT_SMALL,
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        ).pack(side="left")

        # Validation message
        self.validation_label = tk.Label(
            main_frame,
            text="",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.ERROR,
            font=ModernStyle.FONT_SMALL
        )
        self.validation_label.pack(fill="x", pady=(0, 10))

        # Action buttons
        button_frame = tk.Frame(main_frame, bg=ModernStyle.SURFACE)
        button_frame.pack(fill="x")

        ModernButton(
            button_frame,
            text="Cancel",
            command=self._cancel,
            style="secondary"
        ).pack(side="right", padx=(10, 0))

        ModernButton(
            button_frame,
            text="Create Preset",
            command=self._ok
        ).pack(side="right")

        # Key bindings
        self.dialog.bind("<Escape>", lambda e: self._cancel())

        # Add initial category row
        self._add_category_row()

    def _add_category_row(self):
        """Add a new category/percentage input row."""
        row_frame = tk.Frame(self.scrollable_frame, bg=ModernStyle.SURFACE)
        row_frame.pack(fill="x", pady=5, padx=5)

        # Category name entry
        name_var = tk.StringVar()
        name_entry = tk.Entry(
            row_frame,
            textvariable=name_var,
            font=ModernStyle.FONT_SMALL,
            relief="solid",
            bd=1,
            width=20
        )
        name_entry.pack(side="left", padx=(0, 10))
        name_entry.insert(0, "")

        # Percentage entry
        percent_var = tk.StringVar()
        percent_entry = tk.Entry(
            row_frame,
            textvariable=percent_var,
            font=ModernStyle.FONT_SMALL,
            relief="solid",
            bd=1,
            width=8
        )
        percent_entry.pack(side="left", padx=(0, 5))

        # Percentage label
        tk.Label(
            row_frame,
            text="%",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=ModernStyle.FONT_SMALL
        ).pack(side="left", padx=(0, 10))

        # Remove button
        remove_btn = tk.Button(
            row_frame,
            text="✕",
            command=lambda: self._remove_category_row(row_frame, name_var, percent_var),
            bg=ModernStyle.ERROR,
            fg="white",
            font=("Segoe UI", 8),
            relief="flat",
            padx=5,
            pady=2,
            cursor="hand2"
        )
        remove_btn.pack(side="left")

        # Store entry references
        self.category_entries.append((row_frame, name_var, percent_var))

        # Bind percentage changes to update total
        percent_var.trace_add("write", lambda *args: self._update_total())

        # Focus the new entry
        name_entry.focus()

    def _remove_category_row(self, row_frame, name_var, percent_var):
        """Remove a category row."""
        self.category_entries = [
            entry for entry in self.category_entries
            if entry[0] != row_frame
        ]
        row_frame.destroy()
        self._update_total()

    def _update_total(self):
        """Update the total percentage display."""
        total = 0
        for _, _, percent_var in self.category_entries:
            try:
                value = int(percent_var.get())
                if value >= 0:
                    total += value
            except ValueError:
                pass

        self.total_label.config(text=f"Total: {total}%")

        # Update color based on total
        if total == 100:
            self.total_label.config(fg="#008000")  # Green
            self.validation_label.config(text="")
        elif total > 100:
            self.total_label.config(fg=ModernStyle.ERROR)
            self.validation_label.config(text=f"Total exceeds 100% by {total - 100}%")
        else:
            self.total_label.config(fg=ModernStyle.TEXT_SECONDARY)
            self.validation_label.config(text=f"Need {100 - total}% more to reach 100%")

    def _validate(self):
        """Validate all inputs."""
        # Check preset name
        name = self.name_var.get().strip()
        if not name:
            self.validation_label.config(text="Please enter a preset name")
            return None, None

        # Check categories
        percentages = {}
        total = 0

        for _, name_var, percent_var in self.category_entries:
            cat_name = name_var.get().strip().lower()
            if not cat_name:
                continue

            try:
                percent = int(percent_var.get())
                if percent < 0:
                    self.validation_label.config(text=f"Percentage for '{cat_name}' cannot be negative")
                    return None, None
                percentages[cat_name] = percent
                total += percent
            except ValueError:
                self.validation_label.config(text=f"Invalid percentage for '{cat_name}'")
                return None, None

        if not percentages:
            self.validation_label.config(text="Please add at least one category")
            return None, None

        if total != 100:
            self.validation_label.config(text=f"Percentages must sum to 100% (currently {total}%)")
            return None, None

        return name, percentages

    def _ok(self):
        name, percentages = self._validate()
        if name is not None and percentages is not None:
            self.result = (name, percentages)
            self.dialog.destroy()

    def _cancel(self):
        self.result = None
        self.dialog.destroy()

    def show(self):
        self.dialog.wait_window()
        return self.result


class BudgetManagerGUI:
    """
    Modern GUI for Budget Manager with improved UX and error handling.
    
    Features:
    - Modern Material Design-inspired interface
    - Comprehensive error handling and user feedback
    - Responsive layout with proper spacing
    - Status bar for user notifications
    - Input validation and confirmation dialogs
    - Professional styling and hover effects
    """
    
    def __init__(self):
        self.root = tk.Tk()
        self.budget_manager = BudgetManager()

        
        self._setup_window()
        self._setup_styles()
        self._create_widgets()
        self._show_main_menu()
    
    def _setup_window(self):
        """Configure main window properties."""
        self.root.title("Personal Finance Budget Manager")
        self.root.geometry("800x600")
        self.root.configure(bg=ModernStyle.BACKGROUND)
        self.root.resizable(True, True)
        
        # Center window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f"800x600+{x}+{y}")
    
    def _setup_styles(self):
        """Configure ttk styles."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Treeview style
        style.configure(
            "Modern.Treeview",
            background=ModernStyle.SURFACE,
            foreground=ModernStyle.TEXT_PRIMARY,
            fieldbackground=ModernStyle.SURFACE,
            font=ModernStyle.FONT_MEDIUM
        )
        style.configure(
            "Modern.Treeview.Heading",
            background=ModernStyle.PRIMARY,
            foreground="white",
            font=ModernStyle.FONT_MEDIUM
        )
    
    def _create_widgets(self):
        self.main_frame = tk.Frame(self.root, bg=ModernStyle.BACKGROUND)
        self.main_frame.pack(fill="both", expand=True)
        
        # Status bar
        self.status_bar = StatusBar(self.root)
        self.status_bar.pack(side="bottom", fill="x")
        
        self.status_bar.set_status("Budget Manager initialized successfully", "success")
    
    def clear(self):
        """Clear main frame contents."""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def _create_header(self, title: str, subtitle: str = ""):
        """Create header section with title and optional subtitle."""
        header_frame = tk.Frame(self.main_frame, bg=ModernStyle.SURFACE, height=80)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Title
        tk.Label(
            header_frame,
            text=title,
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=ModernStyle.FONT_LARGE
        ).pack(pady=(20, 5))
        
        # Subtitle
        if subtitle:
            tk.Label(
                header_frame,
                text=subtitle,
                bg=ModernStyle.SURFACE,
                fg=ModernStyle.TEXT_SECONDARY,
                font=ModernStyle.FONT_MEDIUM
            ).pack()
    
    def _show_main_menu(self):
        self.clear()
        self._create_header("Budget Manager", "Manage your personal finances")
        content_frame = tk.Frame(self.main_frame, bg=ModernStyle.BACKGROUND)
        content_frame.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Quick stats card
        self._create_stats_card(content_frame)
        
        # Action buttons
        button_frame = tk.Frame(content_frame, bg=ModernStyle.BACKGROUND)
        button_frame.pack(fill="x", pady=20)
        
        buttons = [
            ("View Budget Summary", self._show_budget_summary, "primary"),
            ("Set Balance", self._set_balance_dialog, "secondary"),
            ("Manage Categories", self._show_category_management, "secondary"),
            ("Preset Manager", self._show_preset_manager, "secondary")
        ]
        
        for i, (text, command, style) in enumerate(buttons):
            btn = ModernButton(
                button_frame,
                text=text,
                command=command,
                style=style,
                width=20
            )
            btn.pack(pady=5, fill="x")
    
    def _create_stats_card(self, parent):
        """Create quick stats display card."""
        card_frame = tk.Frame(
            parent, 
            bg=ModernStyle.SURFACE, 
            relief="solid", 
            bd=1
        )
        card_frame.pack(fill="x", pady=(0, 20))
        
        # Card header
        header = tk.Frame(card_frame, bg=ModernStyle.PRIMARY, height=40)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Quick Overview",
            bg=ModernStyle.PRIMARY,
            fg="white",
            font=ModernStyle.FONT_TITLE
        ).pack(pady=10)
        
        # Stats content
        stats_frame = tk.Frame(card_frame, bg=ModernStyle.SURFACE)
        stats_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        balance = self.budget_manager.budget_data.prices.get("balance", 0.0)
        categories = len(self.budget_manager.get_categories())
        presets = len(self.budget_manager.get_preset_names())
        
        stats = [
            ("Current Balance", f"${balance:.2f}"),
            ("Active Categories", str(categories)),
            ("Available Presets", str(presets))
        ]
        
        for label, value in stats:
            row = tk.Frame(stats_frame, bg=ModernStyle.SURFACE)
            row.pack(fill="x", pady=5)
            
            tk.Label(
                row,
                text=label,
                bg=ModernStyle.SURFACE,
                fg=ModernStyle.TEXT_SECONDARY,
                font=ModernStyle.FONT_MEDIUM,
                anchor="w"
            ).pack(side="left")
            
            tk.Label(
                row,
                text=value,
                bg=ModernStyle.SURFACE,
                fg=ModernStyle.TEXT_PRIMARY,
                font=("Segoe UI", 14, "bold"),
                anchor="e"
            ).pack(side="right")
    
    def _show_budget_summary(self):
        """Display comprehensive budget summary."""
        self.clear()
        self._create_header("Budget Summary", "Current allocation and percentages")
        
        content_frame = tk.Frame(self.main_frame, bg=ModernStyle.BACKGROUND)
        content_frame.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Create Treeview for budget display
        columns = ("Category", "Amount", "Percentage")
        tree = ttk.Treeview(
            content_frame, 
            columns=columns, 
            show="headings",
            style="Modern.Treeview",
            height=10
        )
        
        # Configure columns
        tree.heading("Category", text="Category", anchor="w")
        tree.heading("Amount", text="Amount", anchor="e")
        tree.heading("Percentage", text="Percentage", anchor="e")
        
        tree.column("Category", width=200, anchor="w")
        tree.column("Amount", width=150, anchor="e")
        tree.column("Percentage", width=100, anchor="e")
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Populate data
        balance = self.budget_manager.budget_data.prices["balance"]
        tree.insert("", "end", values=("Balance", f"${balance:.2f}", "100%"), tags=("balance",))
        
        total_allocated = 0
        for category in self.budget_manager.get_categories():
            amount = self.budget_manager.budget_data.prices[category]
            percentage = self.budget_manager.budget_data.percentages.get(category, 0)
            tree.insert("", "end", values=(category.title(), f"${amount:.2f}", f"{percentage}%"))
            total_allocated += amount
        
        # Add total row
        tree.insert("", "end", values=("Total Allocated", f"${total_allocated:.2f}", ""), tags=("total",))
        
        # Style tags
        tree.tag_configure("balance", background="#FFFFFF")
        tree.tag_configure("total", background="#FFFFFF", font=("Segoe UI", 12, "bold"))
        
        button_frame = tk.Frame(self.main_frame, bg=ModernStyle.BACKGROUND)
        button_frame.pack(fill="x", padx=40, pady=20)
        
        ModernButton(
            button_frame,
            text="← Back to Main",
            command=self._show_main_menu,
            style="secondary"
        ).pack(side="left")
        
        ModernButton(
            button_frame,
            text="Edit Categories",
            command=self._show_category_management
        ).pack(side="right")
    
    def _set_balance_dialog(self):
        """Show dialog to set new balance."""
        current_balance = self.budget_manager.budget_data.prices.get("balance", 0.0)
        
        dialog = InputDialog(
            self.root,
            title="Set Balance",
            prompt="Enter new total balance:",
            default=str(current_balance)
        )
        
        result = dialog.show()
        if result is not None:
            try:
                new_balance = float(result)
                message = self.budget_manager.set_balance(new_balance)
                self.status_bar.set_status(message, "success")
                self._show_main_menu()  # Refresh display
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number.")
                self.status_bar.set_status("Invalid balance entered", "error")
            except KeyError as e:
                messagebox.showerror("Validation Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def _show_category_management(self):
        """Display category management interface."""
        self.clear()
        self._create_header("Category Management", "Add, edit, or remove budget categories")
        
        content_frame = tk.Frame(self.main_frame, bg=ModernStyle.BACKGROUND)
        content_frame.pack(fill="both", expand=True, padx=40, pady=20)
        
        list_frame = tk.Frame(content_frame, bg=ModernStyle.SURFACE, relief="solid", bd=1)
        list_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # List header
        header = tk.Frame(list_frame, bg=ModernStyle.PRIMARY, height=40)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Current Categories",
            bg=ModernStyle.PRIMARY,
            fg="white",
            font=ModernStyle.FONT_TITLE
        ).pack(pady=10)
        
        # Category list with edit controls
        categories_container = tk.Frame(list_frame, bg=ModernStyle.SURFACE)
        categories_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        for category in self.budget_manager.get_categories():
            self._create_category_row(categories_container, category)
        
        # Control buttons
        button_frame = tk.Frame(content_frame, bg=ModernStyle.BACKGROUND)
        button_frame.pack(fill="x")
        
        ModernButton(
            button_frame,
            text="← Back",
            command=self._show_main_menu,
            style="secondary"
        ).pack(side="left")
        
        ModernButton(
            button_frame,
            text="+ Add Category",
            command=self._add_category_dialog,
            style="success"
        ).pack(side="right")
    
    def _create_category_row(self, parent, category):
        """Create a row for category management."""
        row_frame = tk.Frame(parent, bg=ModernStyle.SURFACE)
        row_frame.pack(fill="x", pady=5)
        
        # Category info
        info_frame = tk.Frame(row_frame, bg=ModernStyle.SURFACE)
        info_frame.pack(side="left", fill="x", expand=True)
        
        amount = self.budget_manager.budget_data.prices[category]
        percentage = self.budget_manager.budget_data.percentages.get(category, 0)
        
        tk.Label(
            info_frame,
            text=category.title(),
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=("Segoe UI", 12, "bold"),
            anchor="w"
        ).pack(anchor="w")
        
        tk.Label(
            info_frame,
            text=f"${amount:.2f} ({percentage}%)",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_SECONDARY,
            font=ModernStyle.FONT_SMALL,
            anchor="w"
        ).pack(anchor="w")
        
        # Control buttons
        controls_frame = tk.Frame(row_frame, bg=ModernStyle.SURFACE)
        controls_frame.pack(side="right")
        
        edit_btn = tk.Button(
            controls_frame,
            text="Edit",
            command=lambda c=category: self._edit_category_dialog(c),
            bg=ModernStyle.PRIMARY,
            fg="white",
            font=("Segoe UI", 10),
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        edit_btn.pack(side="left", padx=(0, 5))
        
        delete_btn = tk.Button(
            controls_frame,
            text="Delete",
            command=lambda c=category: self._delete_category_confirm(c),
            bg=ModernStyle.ERROR,
            fg="white",
            font=("Segoe UI", 10),
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        delete_btn.pack(side="left")
    
    def _add_category_dialog(self):
        """Show dialog to add new category."""
        dialog = InputDialog(
            self.root,
            title="Add Category",
            prompt="Enter category name:",
            default=""
        )
        
        result = dialog.show()
        if result and result.strip():
            try:
                message = self.budget_manager.add_category(result.strip())
                self.status_bar.set_status(message, "success")
                self._show_category_management()  # Refresh display
            except KeyError as e:
                messagebox.showerror("Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def _edit_category_dialog(self, category):
        """Show dialog to edit category percentage."""
        current_percentage = self.budget_manager.budget_data.percentages.get(category, 0)
        
        dialog = InputDialog(
            self.root,
            title=f"Edit {category.title()}",
            prompt="Enter new percentage:",
            default=str(current_percentage)
        )
        
        result = dialog.show()
        if result is not None:
            try:
                new_percentage = int(result)
                if new_percentage < 0:
                    raise ValueError("Percentage cannot be negative")
                
                # Update percentage
                new_percentages = self.budget_manager.budget_data.percentages.copy()
                new_percentages[category] = new_percentage
                
                message = self.budget_manager.set_percentages(new_percentages)
                self.status_bar.set_status(f"{category.title()} updated to {new_percentage}%", "success")
                self._show_category_management()  # Refresh display
                
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid percentage number.")
                self.status_bar.set_status("Invalid percentage entered", "error")
            except KeyError as e:
                messagebox.showerror("Validation Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def _delete_category_confirm(self, category):
        """Confirm and delete category."""
        if messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete the '{category.title()}' category?\n\nThis action cannot be undone."
        ):
            try:
                message = self.budget_manager.remove_category(category)
                self.status_bar.set_status(message, "success")
                self._show_category_management()  # Refresh display
            except KeyError as e:
                messagebox.showerror("Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def _show_preset_manager(self):
        """Display preset management interface."""
        self.clear()
        self._create_header("Preset Manager", "Create and manage budget presets")
        
        content_frame = tk.Frame(self.main_frame, bg=ModernStyle.BACKGROUND)
        content_frame.pack(fill="both", expand=True, padx=40, pady=20)
        
        list_frame = tk.Frame(content_frame, bg=ModernStyle.SURFACE, relief="solid", bd=1)
        list_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # List header
        header = tk.Frame(list_frame, bg=ModernStyle.PRIMARY, height=40)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Available Presets",
            bg=ModernStyle.PRIMARY,
            fg="white",
            font=ModernStyle.FONT_TITLE
        ).pack(pady=10)
        
        presets_container = tk.Frame(list_frame, bg=ModernStyle.SURFACE)
        presets_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        for preset_name in self.budget_manager.get_preset_names():
            self._create_preset_row(presets_container, preset_name)
        
        # Control buttons
        button_frame = tk.Frame(content_frame, bg=ModernStyle.BACKGROUND)
        button_frame.pack(fill="x")
        
        ModernButton(
            button_frame,
            text="← Back",
            command=self._show_main_menu,
            style="secondary"
        ).pack(side="left")
        
        ModernButton(
            button_frame,
            text="+ Create Preset",
            command=self._create_preset_dialog,
            style="success"
        ).pack(side="right")
    
    def _create_preset_row(self, parent, preset_name):
        """Create a row for preset management."""
        row_frame = tk.Frame(parent, bg=ModernStyle.SURFACE)
        row_frame.pack(fill="x", pady=5)
        
        # Preset info
        info_frame = tk.Frame(row_frame, bg=ModernStyle.SURFACE)
        info_frame.pack(side="left", fill="x", expand=True)
        
        tk.Label(
            info_frame,
            text=preset_name.title(),
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_PRIMARY,
            font=("Segoe UI", 12, "bold"),
            anchor="w"
        ).pack(anchor="w")
        
        # Show categories count
        categories_count = len(self.budget_manager.presets[preset_name])
        tk.Label(
            info_frame,
            text=f"{categories_count} categories",
            bg=ModernStyle.SURFACE,
            fg=ModernStyle.TEXT_SECONDARY,
            font=ModernStyle.FONT_SMALL,
            anchor="w"
        ).pack(anchor="w")
        
        # Control buttons
        controls_frame = tk.Frame(row_frame, bg=ModernStyle.SURFACE)
        controls_frame.pack(side="right")
        
        view_btn = tk.Button(
            controls_frame,
            text="View",
            command=lambda p=preset_name: self._view_preset_dialog(p),
            bg=ModernStyle.TEXT_SECONDARY,
            fg="white",
            font=("Segoe UI", 10),
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        view_btn.pack(side="left", padx=(0, 5))
        
        apply_btn = tk.Button(
            controls_frame,
            text="Apply",
            command=lambda p=preset_name: self._apply_preset_confirm(p),
            bg=ModernStyle.SECONDARY,
            fg="white",
            font=("Segoe UI", 10),
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        apply_btn.pack(side="left", padx=(0, 5))
        
        if preset_name != "default":  # Don't allow deleting default preset
            delete_btn = tk.Button(
                controls_frame,
                text="Delete",
                command=lambda p=preset_name: self._delete_preset_confirm(p),
                bg=ModernStyle.ERROR,
                fg="white",
                font=("Segoe UI", 10),
                relief="flat",
                padx=15,
                pady=5,
                cursor="hand2"
            )
            delete_btn.pack(side="left")
    
    def _view_preset_dialog(self, preset_name):
        """Show preset details in a dialog."""
        summary = self.budget_manager.get_preset_summary(preset_name)
        messagebox.showinfo(f"Preset: {preset_name.title()}", summary)
    
    def _apply_preset_confirm(self, preset_name):
        """Confirm and apply preset."""
        if messagebox.askyesno(
            "Apply Preset",
            f"Apply the '{preset_name.title()}' preset?\n\nThis will update your current budget allocations."
        ):
            try:
                message = self.budget_manager.apply_preset(preset_name)
                self.status_bar.set_status(f"Applied preset: {preset_name.title()}", "success")
                self._show_main_menu()  # Go back to main menu
            except KeyError as e:
                messagebox.showerror("Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def _delete_preset_confirm(self, preset_name):
        """Confirm and delete preset."""
        if messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete the '{preset_name.title()}' preset?\n\nThis action cannot be undone."
        ):
            try:
                message = self.budget_manager.delete_preset(preset_name)
                self.status_bar.set_status(message, "success")
                self._show_preset_manager()  # Refresh display
            except KeyError as e:
                messagebox.showerror("Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def _create_preset_dialog(self):
        """Show dialog to create new preset with categories and percentages."""
        dialog = CreatePresetDialog(self.root)
        result = dialog.show()

        if result is not None:
            name, percentages = result
            try:
                message = self.budget_manager.create_preset(name, percentages)
                self.status_bar.set_status(message, "success")
                self._show_preset_manager()
            except ValueError as e:
                messagebox.showerror("Error", str(e))
                self.status_bar.set_status(str(e), "error")
    
    def run(self):
        """Start the GUI application."""
    
        issues = self.budget_manager.validate_data_integrity()
        if issues:
            warning_msg = "Data integrity issues found:\n\n" + "\n".join(f"• {issue}" for issue in issues)
            messagebox.showwarning("Data Integrity Warning", warning_msg)
            self.status_bar.set_status("Data integrity issues detected", "warning")
        
        self.root.mainloop()
        
    

def main():
    """Main entry point for the application."""
    try:
        app = BudgetManagerGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("Startup Error", f"Failed to start Budget Manager:\n\n{e}")


if __name__ == "__main__":
    main()