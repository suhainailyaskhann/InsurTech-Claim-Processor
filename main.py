import tkinter as tk
from tkinter import ttk, messagebox

from models.claims import HealthClaim, AutoClaim, PropertyClaim
from models.exceptions import (
    InvalidClaimAmountError,
    PolicyExpiredException,
    DuplicateClaimIDError,
    ClaimNotFoundError,
)
from core.data_structures import ClaimQueue, AppealStack, ClaimHistoryList
from core.processing_engine import ProcessingEngine


class InsurTechApp:
    def __init__(self, root):
        self.root = root
        self.root.title("InsurTech — Automated Claim Processor")
        self.root.geometry("1120x740")
        self.root.minsize(980, 660)
        self.root.configure(bg="#F1F5F9")

        # Core OOP & Data Structure instances
        self.pending_queue = ClaimQueue()
        self.appeal_stack = AppealStack()
        self.history_list = ClaimHistoryList()
        self.engine = ProcessingEngine()
        self.approved_claims = []
        self.is_ranked_view = False

        self._configure_styles()
        self._load_existing_data()
        self._build_ui()
        self._refresh_all_views()

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background="#F1F5F9")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("TNotebook", background="#F1F5F9", borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=(16, 8),
            background="#E2E8F0",
            foreground="#334155",
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#FFFFFF")],
            foreground=[("selected", "#0F172A")],
        )
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=28,
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground="#0F172A",
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#E2E8F0",
            foreground="#0F172A",
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1E3A8A")],
        )

    def _load_existing_data(self):
        for claim in self.engine.load_claims_objects():
            try:
                self.history_list.append(claim)
                status = claim.get_status()
                if status == "Pending":
                    self.pending_queue.enqueue(claim)
                elif status == "Denied":
                    self.appeal_stack.push(claim)
                elif status in ("Approved", "Approved (Appeal)"):
                    self.approved_claims.append(claim)
            except DuplicateClaimIDError:
                continue

    def _build_ui(self):
        # Top Header Bar
        header = tk.Frame(self.root, bg="#0F172A", height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="InsurTech  |  Automated Claim Processor",
            font=("Segoe UI", 16, "bold"),
            bg="#0F172A",
            fg="#FFFFFF",
        ).pack(side="left", padx=24, pady=14)

        # KPI Cards Row
        kpi_frame = tk.Frame(self.root, bg="#F1F5F9")
        kpi_frame.pack(fill="x", padx=20, pady=(16, 10))

        self.kpi_total = self._create_kpi_card(kpi_frame, "TOTAL CLAIMS", "0", "#2563EB")
        self.kpi_pending = self._create_kpi_card(kpi_frame, "PENDING QUEUE", "0", "#D97706")
        self.kpi_appeals = self._create_kpi_card(kpi_frame, "APPEALS STACK", "0", "#DC2626")
        self.kpi_payout = self._create_kpi_card(kpi_frame, "APPROVED PAYOUTS", "$0.00", "#059669")

        # Main Body Split (Left: Form, Right: Tabs)
        body = tk.Frame(self.root, bg="#F1F5F9")
        body.pack(fill="both", expand=True, padx=20, pady=(4, 12))

        self._build_left_form(body)
        self._build_right_tabs(body)

        # Bottom Status Bar
        self.status_var = tk.StringVar(
            value="Ready. Claims auto-save to data/claims.json on submission."
        )
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg="#334155",
            padx=16,
            pady=6,
        )
        status_bar.pack(fill="x", side="bottom")

    def _create_kpi_card(self, parent, title, value, accent):
        card = tk.Frame(
            parent, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1
        )
        card.pack(side="left", fill="x", expand=True, padx=6)

        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        tk.Label(
            card, text=title, font=("Segoe UI", 8, "bold"), bg="#FFFFFF", fg="#64748B"
        ).pack(anchor="w", padx=14, pady=(10, 2))
        val_lbl = tk.Label(
            card, text=value, font=("Segoe UI", 18, "bold"), bg="#FFFFFF", fg="#0F172A"
        )
        val_lbl.pack(anchor="w", padx=14, pady=(0, 10))
        return val_lbl

    def _build_left_form(self, parent):
        form_card = tk.Frame(
            parent,
            bg="#FFFFFF",
            width=320,
            highlightbackground="#CBD5E1",
            highlightthickness=1,
        )
        form_card.pack(side="left", fill="y", padx=(6, 12))
        form_card.pack_propagate(False)

        tk.Label(
            form_card,
            text="Submit New Claim",
            font=("Segoe UI", 12, "bold"),
            bg="#FFFFFF",
            fg="#0F172A",
        ).pack(anchor="w", padx=16, pady=(10, 2))

        tk.Label(
            form_card,
            text="Press Enter or click Submit to auto-save file to .json",
            font=("Segoe UI", 8),
            bg="#FFFFFF",
            fg="#64748B",
        ).pack(anchor="w", padx=16, pady=(0, 8))

        # Claim ID
        self.var_id = tk.StringVar()
        self._add_labeled_entry(form_card, "Claim ID (Numeric)", self.var_id)

        # Customer Name
        self.var_name = tk.StringVar()
        self._add_labeled_entry(form_card, "Customer Name", self.var_name)

        # Claim Amount
        self.var_amount = tk.StringVar()
        self.var_amount.trace_add("write", lambda *_: self._update_payout_preview())
        self._add_labeled_entry(form_card, "Claim Amount ($)", self.var_amount)

        # Claim Type
        tk.Label(
            form_card,
            text="Policy Type",
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#334155",
        ).pack(anchor="w", padx=16, pady=(6, 2))

        self.var_type = tk.StringVar(value="Health")
        self.var_type.trace_add("write", lambda *_: self._update_payout_preview())
        type_frame = tk.Frame(form_card, bg="#FFFFFF")
        type_frame.pack(fill="x", padx=16, pady=(0, 4))

        for label in ("Health", "Auto", "Property"):
            tk.Radiobutton(
                type_frame,
                text=label,
                variable=self.var_type,
                value=label,
                font=("Segoe UI", 9),
                bg="#FFFFFF",
                activebackground="#FFFFFF",
                fg="#0F172A",
            ).pack(side="left", padx=(0, 10))

        # Policy Active Checkbox
        self.var_active = tk.BooleanVar(value=True)
        tk.Checkbutton(
            form_card,
            text="Policy is Active",
            variable=self.var_active,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            activebackground="#FFFFFF",
            fg="#0F172A",
        ).pack(anchor="w", padx=14, pady=(2, 8))

        # Live Payout Preview Box
        preview_box = tk.Frame(
            form_card, bg="#EFF6FF", highlightbackground="#BFDBFE", highlightthickness=1
        )
        preview_box.pack(fill="x", padx=16, pady=(0, 10))
        tk.Label(
            preview_box,
            text="Estimated Payout Preview",
            font=("Segoe UI", 8, "bold"),
            bg="#EFF6FF",
            fg="#1D4ED8",
        ).pack(anchor="w", padx=10, pady=(6, 0))
        self.lbl_preview = tk.Label(
            preview_box,
            text="$0.00",
            font=("Segoe UI", 14, "bold"),
            bg="#EFF6FF",
            fg="#1E3A8A",
        )
        self.lbl_preview.pack(anchor="w", padx=10, pady=(0, 6))

        # Submit Button
        submit_btn = tk.Button(
            form_card,
            text="Save Claim",
            command=self._submit_claim,
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            pady=7,
        )
        submit_btn.pack(fill="x", padx=16, pady=(0, 10))

        # Bind Enter key
        self.root.bind("<Return>", lambda event: self._handle_enter_key())

    def _add_labeled_entry(self, parent, label_text, text_var):
        tk.Label(
            parent,
            text=label_text,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#334155",
        ).pack(anchor="w", padx=16, pady=(4, 1))
        entry = tk.Entry(
            parent,
            textvariable=text_var,
            font=("Segoe UI", 10),
            bg="#F8FAFC",
            fg="#0F172A",
            relief="solid",
            bd=1,
        )
        entry.pack(fill="x", padx=16, ipady=3)
        return entry

    def _build_right_tabs(self, parent):
        right_frame = tk.Frame(parent, bg="#F1F5F9")
        right_frame.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill="both", expand=True)

        # Tab 1: Pending Queue (FIFO)
        tab_pending = tk.Frame(self.notebook, bg="#FFFFFF")
        self.notebook.add(tab_pending, text="Pending Queue")

        p_toolbar = tk.Frame(tab_pending, bg="#FFFFFF")
        p_toolbar.pack(fill="x", padx=14, pady=12)

        self._make_btn(
            p_toolbar, "Approve Next", "#059669", lambda: self._process_next("a")
        ).pack(side="left", padx=(0, 8))
        self._make_btn(
            p_toolbar, "Deny Next -> Appeals", "#DC2626", lambda: self._process_next("d")
        ).pack(side="left", padx=(0, 8))
        self._make_btn(
            p_toolbar, "Rank by Payout", "#2563EB", self._rank_pending
        ).pack(side="right")
        self._make_btn(
            p_toolbar, "Order", "#64748B", self._restore_fifo_view
        ).pack(side="right", padx=(0, 8))

        self.tree_pending = self._create_claims_table(tab_pending)

        # Tab 2: Appeals Stack (LIFO)
        tab_appeals = tk.Frame(self.notebook, bg="#FFFFFF")
        self.notebook.add(tab_appeals, text="Appeals Stack")

        a_toolbar = tk.Frame(tab_appeals, bg="#FFFFFF")
        a_toolbar.pack(fill="x", padx=14, pady=12)

        self._make_btn(
            a_toolbar,
            "Overturn & Approve Latest",
            "#059669",
            lambda: self._review_appeal(True),
        ).pack(side="left", padx=(0, 8))
        self._make_btn(
            a_toolbar,
            "Uphold Denial (Permanent)",
            "#DC2626",
            lambda: self._review_appeal(False),
        ).pack(side="left")

        self.tree_appeals = self._create_claims_table(tab_appeals)

        # Tab 3: History & Binary Search
        tab_history = tk.Frame(self.notebook, bg="#FFFFFF")
        self.notebook.add(tab_history, text="History & Search")

        h_toolbar = tk.Frame(tab_history, bg="#FFFFFF")
        h_toolbar.pack(fill="x", padx=14, pady=12)

        tk.Label(
            h_toolbar,
            text="Search ID:",
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#334155",
        ).pack(side="left", padx=(0, 6))

        self.var_search = tk.StringVar()
        self.search_entry = tk.Entry(
            h_toolbar,
            textvariable=self.var_search,
            width=14,
            font=("Segoe UI", 10),
            bg="#F8FAFC",
            relief="solid",
            bd=1,
        )
        self.search_entry.pack(side="left", ipady=4, padx=(0, 8))

        self._make_btn(h_toolbar, "Search", "#2563EB", self._search_history).pack(
            side="left", padx=(0, 6)
        )
        self._make_btn(h_toolbar, "Show All", "#64748B", self._refresh_history_table).pack(
            side="left"
        )
        self._make_btn(h_toolbar, "Export CSV Report", "#0F172A", self._export_csv).pack(
            side="right"
        )

        self.tree_history = self._create_claims_table(tab_history)

    def _make_btn(self, parent, text, bg, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9, "bold"),
            bg=bg,
            fg="#FFFFFF",
            activebackground=bg,
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
        )

    def _create_claims_table(self, parent):
        cols = ("id", "type", "customer", "amount", "payout", "status")
        container = tk.Frame(parent, bg="#FFFFFF")
        container.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tree = ttk.Treeview(container, columns=cols, show="headings")
        headers = {
            "id": ("Claim ID", 80),
            "type": ("Type", 115),
            "customer": ("Customer Name", 150),
            "amount": ("Amount", 100),
            "payout": ("Payout", 100),
            "status": ("Status", 140),
        }
        for col, (label, width) in headers.items():
            tree.heading(col, text=label)
            tree.column(col, width=width, anchor="center" if col != "customer" else "w")

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree

    def _handle_enter_key(self):
        if self.root.focus_get() == self.search_entry:
            self._search_history()
        else:
            self._submit_claim()

    def _update_payout_preview(self):
        try:
            amount = float(self.var_amount.get())
            class_map = {
                "Health": HealthClaim,
                "Auto": AutoClaim,
                "Property": PropertyClaim,
            }
            temp_claim = class_map[self.var_type.get()](0, "Preview", amount, True)
            self.lbl_preview.config(text=f"${temp_claim.calculate_payout():,.2f}")
        except (ValueError, InvalidClaimAmountError):
            self.lbl_preview.config(text="$0.00")

    def _submit_claim(self):
        try:
            claim_id = int(self.var_id.get().strip())
            name = self.var_name.get().strip()
            if not name:
                messagebox.showerror("Input Error", "Customer Name cannot be empty.")
                return
            amount = float(self.var_amount.get().strip())
            is_active = self.var_active.get()
            c_type = self.var_type.get()

            if c_type == "Health":
                claim = HealthClaim(claim_id, name, amount, is_active)
            elif c_type == "Auto":
                claim = AutoClaim(claim_id, name, amount, is_active)
            else:
                claim = PropertyClaim(claim_id, name, amount, is_active)

            # Append to history first so DuplicateClaimIDError blocks duplicate entry
            self.history_list.append(claim)
            self.pending_queue.enqueue(claim)
            self.engine.save_claims_json(self.history_list.get_all())

            # Clear inputs
            self.var_id.set("")
            self.var_name.set("")
            self.var_amount.set("")
            self.lbl_preview.config(text="$0.00")

            self.is_ranked_view = False
            self._refresh_all_views()
            self.status_var.set(
                f"Claim #{claim.get_claim_id()} ({name}) added and auto-saved to data/claims.json."
            )
        except (InvalidClaimAmountError, PolicyExpiredException, DuplicateClaimIDError) as e:
            messagebox.showerror("Validation Error", str(e))
        except ValueError:
            messagebox.showerror(
                "Input Error", "Please enter valid numeric values for Claim ID and Amount."
            )

    def _process_next(self, decision):
        claim = self.pending_queue.dequeue()
        if not claim:
            messagebox.showinfo("Queue Empty", "No pending claims in the FIFO queue.")
            return

        if decision == "a":
            claim.set_status("Approved")
            self.approved_claims.append(claim)
            self.status_var.set(
                f"Claim #{claim.get_claim_id()} Approved and auto-saved to JSON."
            )
        else:
            claim.set_status("Denied")
            self.appeal_stack.push(claim)
            self.status_var.set(
                f"Claim #{claim.get_claim_id()} Denied, pushed to Appeals Stack, and auto-saved to JSON."
            )

        self.engine.save_claims_json(self.history_list.get_all())
        self.is_ranked_view = False
        self._refresh_all_views()

    def _review_appeal(self, overturn):
        claim = self.appeal_stack.pop()
        if not claim:
            messagebox.showinfo("Appeals Empty", "No denied claims in the Appeals Stack.")
            return

        if overturn:
            claim.set_status("Approved (Appeal)")
            self.approved_claims.append(claim)
            self.status_var.set(
                f"Appeal for Claim #{claim.get_claim_id()} Overturned & Approved (auto-saved)."
            )
        else:
            claim.set_status("Permanently Denied")
            self.status_var.set(
                f"Appeal for Claim #{claim.get_claim_id()} Permanently Denied (auto-saved)."
            )

        self.engine.save_claims_json(self.history_list.get_all())
        self._refresh_all_views()

    def _rank_pending(self):
        pending = self.pending_queue.get_all()
        if not pending:
            messagebox.showinfo("Queue Empty", "No pending claims to sort.")
            return
        ranked = self.engine.bubble_sort_by_payout(pending)
        self.is_ranked_view = True
        self._populate_tree(self.tree_pending, ranked)
        self.status_var.set(
            "Pending claims ranked highest-to-lowest")

    def _restore_fifo_view(self):
        self.is_ranked_view = False
        self._populate_tree(self.tree_pending, self.pending_queue.get_all())
        self.status_var.set("Showing pending claims in arrival order.")

    def _search_history(self):
        try:
            target_id = int(self.var_search.get().strip())
            found = self.engine.binary_search_by_id(self.history_list.get_all(), target_id)
            self._populate_tree(self.tree_history, [found])
            self.status_var.set(
                f"Binary Search found Claim #{found.get_claim_id()} ({found.get_customer_name()})."
            )
        except ClaimNotFoundError as e:
            messagebox.showerror("Claim Not Found", str(e))
        except ValueError:
            messagebox.showerror("Input Error", "Enter a valid numeric Claim ID to search.")

    def _export_csv(self):
        all_claims = self.history_list.get_all()
        if not all_claims:
            messagebox.showinfo("No Data", "No claims available to export.")
            return
        self.engine.export_monthly_report_csv(all_claims)
        self.status_var.set("Exported monthly report to data/reports.csv.")
        messagebox.showinfo(
            "Export Complete", "Monthly financial report saved to data/reports.csv."
        )

    def _populate_tree(self, tree, claims):
        for row in tree.get_children():
            tree.delete(row)
        for c in claims:
            d = c.to_dict()
            tree.insert(
                "",
                "end",
                values=(
                    d["claim_id"],
                    d["type"],
                    d["customer_name"],
                    f"${d['claim_amount']:,.2f}",
                    f"${d['payout']:,.2f}",
                    d["status"],
                ),
            )

    def _refresh_history_table(self):
        self.var_search.set("")
        self._populate_tree(self.tree_history, self.history_list.get_all())

    def _refresh_all_views(self):
        all_claims = self.history_list.get_all()
        pending = self.pending_queue.get_all()
        appeals = self.appeal_stack.get_all()

        if self.is_ranked_view:
            self._populate_tree(self.tree_pending, self.engine.bubble_sort_by_payout(pending))
        else:
            self._populate_tree(self.tree_pending, pending)

        self._populate_tree(self.tree_appeals, appeals)
        self._populate_tree(self.tree_history, all_claims)

        total_payout = sum(c.calculate_payout() for c in self.approved_claims)
        self.kpi_total.config(text=str(len(all_claims)))
        self.kpi_pending.config(text=str(len(pending)))
        self.kpi_appeals.config(text=str(len(appeals)))
        self.kpi_payout.config(text=f"${total_payout:,.2f}")


def main():
    root = tk.Tk()
    InsurTechApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()