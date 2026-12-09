import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
import subprocess
import sys
import os
import json
import threading
import urllib.request

PURPLE = "#4932C9"
WHITE = "#FFFFFF"
BG = "#F2F3F8"
DARK = "#14213D"
GRAY = "#75849A"

BASE = Path(__file__).resolve().parent
VIDEOS = BASE / "tutorials"

LESSONS = {
    "Getting Started": [
        "Open AEGIS Enterprise.",
        "Select the security module you need.",
        "Begin with read-only diagnostics.",
        "Review findings before taking action.",
        "Document your results in AI Report Studio."
    ],
    "Firewall Health Scan": [
        "Open Firewall Guardian.",
        "Click Firewall Health Scan.",
        "Review Domain, Private and Public profiles.",
        "Check whether firewall protection is enabled.",
        "Investigate warnings before making changes."
    ],
    "Firewall Threat Detection": [
        "Open Firewall Guardian.",
        "Click Threat Detection.",
        "Review available firewall and security events.",
        "Investigate unusual connections and rule changes.",
        "Verify suspicious activity using additional evidence.",
        "Export findings for further investigation."
    ],
    "Firewall Repair": [
        "Run Firewall Health Scan.",
        "Identify the reported configuration problem.",
        "Obtain administrator authorization.",
        "Create a firewall backup.",
        "Review the proposed Firewall Repair action.",
        "Approve only necessary changes.",
        "Run another scan and verify connectivity."
    ],
    "Firewall Hardening": [
        "Review current firewall profiles.",
        "Identify unnecessary inbound allow rules.",
        "Confirm required business applications.",
        "Create a firewall backup.",
        "Review Firewall Hardening recommendations.",
        "Apply approved changes only.",
        "Verify business services still operate."
    ],
    "Network Monitoring": [
        "Open Live Network Monitoring.",
        "Review active network connections.",
        "Identify unfamiliar processes or addresses.",
        "Compare activity with expected network usage.",
        "Document suspicious findings."
    ],
    "Digital Forensics": [
        "Open Digital Forensics.",
        "Identify authorized evidence sources.",
        "Preserve original evidence.",
        "Record hashes and collection details.",
        "Analyze copies instead of originals.",
        "Document findings and chain of custody."
    ],
    "Business Compliance": [
        "Open Business Compliance.",
        "Create or load a company profile.",
        "Select an applicable security framework.",
        "Complete the compliance assessment.",
        "Document risks and mitigation actions.",
        "Export a report for professional review."
    ],
    "AI Report Studio": [
        "Open AI Report Studio.",
        "Enter the company or organization.",
        "Select the report type.",
        "Enter verified security findings.",
        "Click Generate Report or Generate with AI.",
        "Review and edit the report.",
        "Export as Text, Word, PDF or PowerPoint."
    ],
    "Incident Response": [
        "Identify and document the security alert.",
        "Determine affected systems.",
        "Preserve relevant evidence.",
        "Notify authorized security personnel.",
        "Apply approved containment measures.",
        "Verify recovery and document lessons learned."
    ]
}

MODULES = {
    "Enterprise": "aegis_enterprise.py",
    "Firewall Guardian": "aegis_firewall.py",
    "Network Monitoring": "aegis_sentinel.py",
    "Digital Forensics": "aegis_forensics.py",
    "Business Compliance": "aegis_compliance.py",
    "AI Report Studio": "aegis_reports.py"
}

GLOSSARY = """
FIREWALL
Controls permitted network traffic.

IP ADDRESS
Identifies a network interface.

THREAT DETECTION
Identifies activity requiring investigation.

HARDENING
Reduces unnecessary security exposure.

INCIDENT RESPONSE
Organized response to security incidents.

DIGITAL FORENSICS
Preservation and examination of digital evidence.

HASH
A digital fingerprint used to verify data integrity.

RISK
Potential harm associated with a threat.

COMPLIANCE
Meeting applicable requirements and policies.

FALSE POSITIVE
An alert that does not represent an actual threat.

INBOUND RULE
Controls incoming network traffic.

OUTBOUND RULE
Controls outgoing network traffic.
"""

QUIZ = [
    (
        "What should you do before changing firewall settings?",
        ["Disable protection", "Create a backup", "Delete all rules"],
        1
    ),
    (
        "Does an unfamiliar IP prove someone is hacking you?",
        ["Yes", "No, investigate additional evidence", "Always"],
        1
    ),
    (
        "What should you do with original forensic evidence?",
        ["Modify it", "Delete it", "Preserve it"],
        2
    ),
    (
        "What is required before applying firewall repairs?",
        ["Administrator authorization", "Nothing", "Disable antivirus"],
        0
    ),
    (
        "Should AI-generated security reports be reviewed?",
        ["No", "Yes, by an authorized person", "Never"],
        1
    )
]


class AegisTraining:

    def __init__(self, root):
        self.root = root
        self.root.title("AEGIS | Training & Support v2.2")
        self.root.geometry("1250x800")
        self.root.minsize(950, 650)
        self.root.configure(bg=BG)

        self.lesson = "Getting Started"
        self.step = 0
        self.question = 0
        self.score = 0

        sidebar = tk.Frame(root, bg=WHITE, width=250)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="AEGIS",
            font=("Segoe UI", 32, "bold"),
            fg=PURPLE, bg=WHITE
        ).pack(pady=(30, 0))

        tk.Label(
            sidebar, text="TRAINING & SUPPORT",
            bg=WHITE, fg=GRAY
        ).pack(pady=(0, 25))

        menu = [
            ("Training Overview", self.home),
            ("Operation Manual", self.manual),
            ("Interactive Walkthrough", self.walkthrough),
            ("Video Tutorial Center", self.videos),
            ("AI Help Assistant", self.ai_help),
            ("Firewall Repair Guide",
             lambda: self.open_lesson("Firewall Repair")),
            ("Firewall Hardening Guide",
             lambda: self.open_lesson("Firewall Hardening")),
            ("Troubleshooting Center", self.troubleshooting),
            ("Practice Mode", self.practice),
            ("Knowledge Test", self.start_quiz),
            ("Security Glossary", self.glossary),
            ("Export Operation Manual", self.export_manual)
        ]

        for title, command in menu:
            tk.Button(
                sidebar, text=title,
                command=command, anchor="w",
                bg=WHITE, fg=DARK,
                activebackground=BG,
                relief="flat",
                font=("Segoe UI", 11),
                padx=15, pady=8
            ).pack(fill="x")

        self.main = tk.Frame(root, bg=BG)
        self.main.pack(
            side="left", fill="both",
            expand=True, padx=25, pady=20
        )

        self.home()

    def page(self, title, subtitle):
        for widget in self.main.winfo_children():
            widget.destroy()

        tk.Label(
            self.main, text=title,
            font=("Segoe UI", 27, "bold"),
            bg=BG, fg=DARK
        ).pack(anchor="w")

        tk.Label(
            self.main, text=subtitle,
            font=("Segoe UI", 11),
            bg=BG, fg=GRAY
        ).pack(anchor="w", pady=(5, 15))

        banner = tk.Frame(self.main, bg=PURPLE)
        banner.pack(fill="x", pady=(0, 15))

        tk.Label(
            banner, text="AEGIS LEARNING CENTER",
            font=("Segoe UI", 21, "bold"),
            bg=PURPLE, fg=WHITE
        ).pack(anchor="w", padx=20, pady=20)

    def button(self, parent, text, command):
        return tk.Button(
            parent, text=text,
            command=command,
            bg=PURPLE, fg=WHITE,
            activebackground="#35249B",
            activeforeground=WHITE,
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=15, pady=10
        )

    def text_panel(self, content):
        box = ScrolledText(
            self.main, wrap="word",
            font=("Segoe UI", 12),
            bg=WHITE, fg=DARK,
            relief="flat", padx=15, pady=15
        )
        box.pack(fill="both", expand=True)
        box.insert("1.0", content)
        box.configure(state="disabled")
        return box

    def home(self):
        self.page(
            "Training & Support Center",
            "Learn. Practice. Investigate. Protect."
        )

        self.text_panel(
            "WELCOME TO AEGIS ENTERPRISE\n\n"
            "This center teaches you how to use AEGIS "
            "through guided lessons and practice exercises.\n\n"
            "RECOMMENDED LEARNING PATH\n\n"
            "1. Read the Operation Manual.\n"
            "2. Complete Getting Started.\n"
            "3. Learn Firewall Health Scan.\n"
            "4. Study Threat Detection.\n"
            "5. Complete Firewall Repair and Hardening.\n"
            "6. Practice incident response.\n"
            "7. Generate a professional security report.\n"
            "8. Complete the Knowledge Test.\n\n"
            "SAFETY REQUIREMENTS\n\n"
            "Only investigate authorized systems.\n"
            "Verify alerts before blocking connections.\n"
            "Back up firewall settings before changes.\n"
            "Obtain administrator approval for repairs.\n"
            "Review all AI-generated recommendations."
        )

    def manual_content(self):
        text = "AEGIS ENTERPRISE OPERATION MANUAL\n\n"

        for name, steps in LESSONS.items():
            text += name.upper() + "\n"
            text += "=" * 40 + "\n"

            for number, step in enumerate(steps, 1):
                text += f"{number}. {step}\n"

            text += "\n"

        return text

    def manual(self):
        self.page(
            "Operation Manual",
            "Step-by-step operating instructions."
        )
        self.text_panel(self.manual_content())

    def export_manual(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="AEGIS_Operation_Manual.txt",
            filetypes=[("Text documents", "*.txt")]
        )

        if path:
            try:
                Path(path).write_text(
                    self.manual_content(),
                    encoding="utf-8"
                )
                messagebox.showinfo(
                    "AEGIS", "Operation manual saved."
                )
            except OSError as error:
                messagebox.showerror("Export Error", str(error))

    def walkthrough(self):
        self.page(
            "Interactive Walkthrough",
            "Select a lesson to begin."
        )

        for name in LESSONS:
            self.button(
                self.main, name,
                lambda n=name: self.open_lesson(n)
            ).pack(fill="x", pady=3)

    def open_lesson(self, name):
        self.lesson = name
        self.step = 0
        self.show_step()

    def show_step(self):
        steps = LESSONS[self.lesson]
        self.page(self.lesson, "Guided training session")

        tk.Label(
            self.main,
            text=f"Step {self.step + 1} of {len(steps)}",
            font=("Segoe UI", 16, "bold"),
            fg=PURPLE, bg=BG
        ).pack(anchor="w")

        progress = ttk.Progressbar(
            self.main, maximum=len(steps),
            value=self.step + 1
        )
        progress.pack(fill="x", pady=10)

        self.text_panel(
            steps[self.step] +
            "\n\nComplete this instruction before "
            "continuing to the next step."
        )

        controls = tk.Frame(self.main, bg=BG)
        controls.pack(fill="x", pady=10)

        self.button(
            controls, "Previous Step", self.previous
        ).pack(side="left", padx=5)

        self.button(
            controls, "Next Step", self.next_step
        ).pack(side="left", padx=5)

        self.button(
            controls, "All Lessons", self.walkthrough
        ).pack(side="left", padx=5)

        if self.lesson.startswith("Firewall"):
            self.button(
                controls, "Open Firewall Guardian",
                lambda: self.launch("Firewall Guardian")
            ).pack(side="right")

    def previous(self):
        self.step = max(0, self.step - 1)
        self.show_step()

    def next_step(self):
        if self.step + 1 < len(LESSONS[self.lesson]):
            self.step += 1
            self.show_step()
        else:
            messagebox.showinfo(
                "Training Complete",
                f"You completed {self.lesson}."
            )
            self.walkthrough()

    def launch(self, name):
        path = BASE / MODULES[name]

        if not path.exists():
            messagebox.showerror(
                "AEGIS", f"Module not found: {path.name}"
            )
            return

        try:
            subprocess.Popen(
                [sys.executable, str(path)],
                cwd=str(BASE)
            )
        except OSError as error:
            messagebox.showerror("Launch Error", str(error))

    def videos(self):
        self.page(
            "Video Tutorial Center",
            "Play locally installed training videos."
        )

        try:
            VIDEOS.mkdir(exist_ok=True)
        except OSError as error:
            self.text_panel(str(error))
            return

        files = sorted(
            p for p in VIDEOS.iterdir()
            if p.is_file() and p.suffix.lower() in
            (".mp4", ".wmv", ".avi", ".mov", ".mkv")
        )

        self.button(
            self.main, "Open Tutorial Folder",
            lambda: os.startfile(str(VIDEOS))
        ).pack(anchor="w", pady=5)

        self.button(
            self.main, "Refresh Video Library",
            self.videos
        ).pack(anchor="w", pady=5)

        if not files:
            self.text_panel(
                "No tutorial videos installed yet.\n\n"
                "Add MP4 training videos to the tutorials "
                "folder and refresh the library.\n\n"
                "PLANNED VIDEO LESSONS\n\n"
                "01 - Enterprise Overview\n"
                "02 - Firewall Health Scan\n"
                "03 - Threat Detection\n"
                "04 - Firewall Repair\n"
                "05 - Firewall Hardening\n"
                "06 - Digital Forensics\n"
                "07 - Business Compliance\n"
                "08 - AI Report Studio\n"
                "09 - Incident Response"
            )
        else:
            for video in files:
                self.button(
                    self.main, video.stem,
                    lambda p=video: os.startfile(str(p))
                ).pack(fill="x", pady=3)

    def ai_help(self):
        self.page(
            "AI Help Assistant",
            "Local AI-powered technical guidance."
        )

        question = ScrolledText(
            self.main, height=5,
            font=("Segoe UI", 12), wrap="word"
        )
        question.pack(fill="x", pady=5)

        output = ScrolledText(
            self.main, wrap="word",
            font=("Segoe UI", 11)
        )

        def ask():
            prompt = question.get("1.0", "end").strip()

            if not prompt:
                return

            output.delete("1.0", "end")
            output.insert("end", "Analyzing your question...")
            ask_button.configure(state="disabled")

            def worker():
                try:
                    payload = json.dumps({
                        "model": "llama3.2:3b",
                        "prompt": (
                            "You are the AEGIS defensive "
                            "cybersecurity training assistant. "
                            "Explain in beginner-friendly steps. "
                            "Never claim an alert proves hacking. "
                            "Require authorization and backups "
                            "before security changes. "
                            "Do not invent software capabilities. "
                            "Treat this manual as reference:\n"
                            + self.manual_content()
                            + "\nUser question:\n" + prompt
                        ),
                        "stream": False
                    }).encode("utf-8")

                    request = urllib.request.Request(
                        "http://127.0.0.1:11434/api/generate",
                        data=payload,
                        headers={
                            "Content-Type": "application/json"
                        }
                    )

                    with urllib.request.urlopen(
                        request, timeout=180
                    ) as response:
                        result = json.loads(response.read())

                    answer = result["response"]

                except Exception as error:
                    answer = (
                        "Local AI is unavailable.\n"
                        "Check that Ollama is running and "
                        "llama3.2:3b is installed.\n\n"
                        + str(error)
                    )

                def display():
                    if output.winfo_exists():
                        output.delete("1.0", "end")
                        output.insert(
                            "end",
                            "AI GUIDANCE - REVIEW REQUIRED\n\n"
                            + answer
                        )
                        ask_button.configure(state="normal")

                self.root.after(0, display)

            threading.Thread(
                target=worker, daemon=True
            ).start()

        ask_button = self.button(
            self.main, "Ask AEGIS AI", ask
        )
        ask_button.pack(anchor="w", pady=10)
        output.pack(fill="both", expand=True)

    def troubleshooting(self):
        self.page(
            "Troubleshooting Center",
            "Diagnose common operational problems."
        )

        self.text_panel(
            "FIREWALL WARNING\n\n"
            "1. Run Firewall Health Scan.\n"
            "2. Review profiles and services.\n"
            "3. Check organizational security policies.\n"
            "4. Obtain approval before repair.\n\n"
            "AI NOT RESPONDING\n\n"
            "1. Confirm Ollama is running.\n"
            "2. Open AI Report Studio.\n"
            "3. Click Check AI Models.\n"
            "4. Confirm llama3.2:3b is available.\n\n"
            "MODULE WILL NOT OPEN\n\n"
            "1. Confirm the module file exists.\n"
            "2. Check Python and required dependencies.\n"
            "3. Review any terminal error messages.\n\n"
            "SUSPICIOUS CONNECTION\n\n"
            "1. Record the IP and process information.\n"
            "2. Verify the connection is unexpected.\n"
            "3. Review relevant security events.\n"
            "4. Obtain approval before blocking traffic.\n\n"
            "REPORT EXPORT FAILURE\n\n"
            "Check destination permissions and available "
            "disk space. Close any existing report file "
            "before attempting another export."
        )

    def practice(self):
        self.page(
            "Practice Mode",
            "Simulated incidents. No system changes."
        )

        scenarios = {
            "Disabled Firewall": (
                "SIMULATION: A firewall profile is disabled.\n\n"
                "Run a health scan, verify policy, obtain "
                "authorization, create a backup and review "
                "the repair procedure."
            ),
            "Suspicious Connection": (
                "SIMULATION: An unfamiliar external IP "
                "appears in network monitoring.\n\n"
                "Identify the associated process, review "
                "security events and verify the connection "
                "before recommending a block."
            ),
            "Business Security Incident": (
                "SIMULATION: An employee reports unusual "
                "computer activity.\n\n"
                "Document the report, preserve evidence, "
                "notify authorized personnel and prepare "
                "an incident response report."
            )
        }

        for name, scenario in scenarios.items():
            self.button(
                self.main, name,
                lambda n=name, s=scenario:
                    self.show_scenario(n, s)
            ).pack(fill="x", pady=5)

    def show_scenario(self, name, scenario):
        self.page(name, "Training simulation")
        self.text_panel(scenario)

        self.button(
            self.main, "Return to Practice", self.practice
        ).pack(anchor="w", pady=10)

    def start_quiz(self):
        self.question = 0
        self.score = 0
        self.show_quiz()

    def show_quiz(self):
        self.page(
            "Knowledge Test",
            f"Question {self.question + 1} of {len(QUIZ)}"
        )

        question, choices, correct = QUIZ[self.question]

        tk.Label(
            self.main, text=question,
            font=("Segoe UI", 17, "bold"),
            wraplength=700, bg=BG, fg=DARK
        ).pack(anchor="w", pady=20)

        for index, choice in enumerate(choices):
            self.button(
                self.main, choice,
                lambda i=index, c=correct:
                    self.answer_quiz(i, c)
            ).pack(fill="x", pady=5)

    def answer_quiz(self, answer, correct):
        if answer == correct:
            self.score += 1
            messagebox.showinfo("AEGIS", "Correct!")
        else:
            messagebox.showinfo(
                "Review",
                "Correct answer:\n" +
                QUIZ[self.question][1][correct]
            )

        self.question += 1

        if self.question < len(QUIZ):
            self.show_quiz()
        else:
            percent = int(self.score / len(QUIZ) * 100)

            self.page(
                "Training Results",
                "Knowledge test completed."
            )

            self.text_panel(
                f"FINAL SCORE: {percent}%\n\n"
                f"Correct answers: {self.score}/{len(QUIZ)}\n\n"
                "Review the Operation Manual and repeat "
                "the test to improve your knowledge.\n\n"
                "This is a training exercise, not a "
                "professional certification."
            )

            self.button(
                self.main, "Retake Test", self.start_quiz
            ).pack(anchor="w", pady=10)

    def glossary(self):
        self.page(
            "Security Glossary",
            "Understand cybersecurity terminology."
        )
        self.text_panel(GLOSSARY)


if __name__ == "__main__":
    root = tk.Tk()
    app = AegisTraining(root)
    root.mainloop()