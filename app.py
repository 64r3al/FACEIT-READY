from __future__ import annotations
import json, subprocess, threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

ROOT=Path(__file__).resolve().parent
SCANNER=ROOT/"scanner"/"scan.ps1"
BG="#080D15"; PANEL="#101925"; ACCENT="#42E8C5"; TEXT="#E8F0F7"; MUTED="#8194A8"
ITEMS=["Windows","TPM 2.0","UEFI","Secure Boot","Virtualization","VBS","Memory Integrity","IOMMU / DMA","Motherboard","BIOS"]

class App:
 def __init__(self,root):
  self.root=root; self.data=None; self.busy=False
  root.title("IVX // FACEIT READY"); root.geometry("1050x720"); root.minsize(900,620); root.configure(bg=BG)
  header=tk.Frame(root,bg=BG); header.pack(fill="x",padx=28,pady=22)
  tk.Label(header,text="IVX_",font=("Segoe UI",25,"bold"),fg=ACCENT,bg=BG).pack(anchor="w")
  tk.Label(header,text="FACEIT READY  /  SYSTEM COMPATIBILITY SCANNER",font=("Consolas",10),fg=MUTED,bg=BG).pack(anchor="w")
  hero=tk.Frame(root,bg=PANEL,highlightbackground="#26384A",highlightthickness=1); hero.pack(fill="x",padx=28,pady=8)
  for line,color in [("╔══════════════════════════════════════════════════════════════════════╗",ACCENT),("║  SCAN YOUR PC. FIND THE BLOCKER. KNOW WHAT TO FIX.                  ║",TEXT),("╚══════════════════════════════════════════════════════════════════════╝",ACCENT)]:
   tk.Label(hero,text=line,font=("Consolas",12,"bold"),fg=color,bg=PANEL).pack(anchor="w",padx=18,pady=2)
  body=tk.Frame(root,bg=BG); body.pack(fill="both",expand=True,padx=28,pady=16)
  side=tk.Frame(body,bg=BG,width=260); side.pack(side="left",fill="y",padx=(0,18)); side.pack_propagate(False)
  self.state=tk.Label(side,text="NOT SCANNED",font=("Segoe UI",20,"bold"),fg=MUTED,bg=PANEL,padx=16,pady=18); self.state.pack(fill="x")
  self.summary=tk.Label(side,text="Run a scan to inspect this PC.",font=("Segoe UI",10),fg=MUTED,bg=PANEL,wraplength=220,justify="left",padx=16,pady=12); self.summary.pack(fill="x",pady=(0,12))
  self.progress=ttk.Progressbar(side,mode="indeterminate"); self.progress.pack(fill="x",pady=8)
  self.scan=tk.Button(side,text="▶  RUN FULL SYSTEM SCAN",command=self.start,bg=ACCENT,fg="#06120F",font=("Segoe UI",10,"bold"),relief="flat",pady=14,cursor="hand2"); self.scan.pack(fill="x",pady=6)
  self.export=tk.Button(side,text="↓  EXPORT REPORT",command=self.save,state="disabled",bg="#142231",fg=TEXT,font=("Segoe UI",10,"bold"),relief="flat",pady=12); self.export.pack(fill="x",pady=6)
  tk.Label(side,text="READ-ONLY • NO BIOS CHANGES\nUNKNOWN ≠ FAILED\nNOT AFFILIATED WITH FACEIT",font=("Consolas",9),fg=MUTED,bg=BG,justify="left").pack(anchor="w",pady=18)
  right=tk.Frame(body,bg=PANEL,highlightbackground="#26384A",highlightthickness=1); right.pack(side="left",fill="both",expand=True)
  tk.Label(right,text="HARDWARE & SECURITY CHECKLIST",font=("Segoe UI",11,"bold"),fg=ACCENT,bg=PANEL).pack(anchor="w",padx=18,pady=16)
  self.rows={}
  for item in ITEMS:
   row=tk.Frame(right,bg=PANEL); row.pack(fill="x",padx=18,pady=7)
   name=tk.Label(row,text=item,font=("Segoe UI",10,"bold"),fg=TEXT,bg=PANEL); name.pack(side="left")
   status=tk.Label(row,text="WAITING",font=("Consolas",9,"bold"),fg=MUTED,bg=PANEL); status.pack(side="right")
   detail=tk.Label(right,text="Awaiting scan",font=("Segoe UI",8),fg=MUTED,bg=PANEL,anchor="w"); detail.pack(fill="x",padx=18)
   self.rows[item]=(status,detail)
   ttk.Separator(right).pack(fill="x",padx=18,pady=5)
  tk.Label(root,text="IVX  /  INDEPENDENT SYSTEM DIAGNOSTICS",font=("Consolas",8),fg=MUTED,bg=BG).pack(anchor="w",padx=28,pady=10)
 def start(self):
  if self.busy:return
  if not SCANNER.exists(): messagebox.showerror("Missing scanner",str(SCANNER)); return
  self.busy=True; self.scan.config(state="disabled",text="SCANNING…"); self.export.config(state="disabled"); self.state.config(text="SCANNING…",fg=ACCENT); self.progress.start(12)
  threading.Thread(target=self.worker,daemon=True).start()
 def worker(self):
  try:
   p=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",str(SCANNER)],capture_output=True,text=True,timeout=90,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
   if p.returncode: raise RuntimeError((p.stderr or p.stdout)[-2000:])
   data=json.loads(p.stdout.strip()); self.root.after(0,self.done,data)
  except Exception as e:self.root.after(0,self.fail,str(e))
 def done(self,data):
  self.data=data; self.busy=False; self.progress.stop(); self.scan.config(state="normal",text="↻  SCAN AGAIN"); self.export.config(state="normal")
  checks=data.get("checks",{}); fails=sum(x.get("status")=="FAIL" for x in checks.values()); warns=sum(x.get("status") in ("WARN","UNKNOWN") for x in checks.values())
  for k,(s,d) in self.rows.items():
   x=checks.get(k,{}); st=x.get("status","UNKNOWN"); s.config(text=st,fg={"PASS":ACCENT,"FAIL":"#FF647C","WARN":"#F3C969","INFO":"#6EA8FF"}.get(st,MUTED)); d.config(text=x.get("detail","No result returned."))
  self.state.config(text="LOOKS READY" if not fails and not warns else (f"{fails} ISSUE(S) FOUND" if fails else "REVIEW REQUIRED"),fg=ACCENT if not fails and not warns else ("#FF647C" if fails else "#F3C969"))
  self.summary.config(text=f"{len(checks)} checks completed\n{fails} confirmed issue(s)\n{warns} warning/unknown result(s)\n\nLocal estimate only; not a FACEIT approval.")
 def fail(self,error):
  self.busy=False; self.progress.stop(); self.scan.config(state="normal",text="▶  RUN FULL SYSTEM SCAN"); self.state.config(text="SCAN ERROR",fg="#FF647C"); self.summary.config(text=error[:400]); messagebox.showerror("Scan failed",error[:2000])
 def save(self):
  if not self.data:return
  p=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON report","*.json"),("Text report","*.txt")],initialfile="IVX_FACEIT_READY_Report.json")
  if not p:return
  Path(p).write_text(json.dumps(self.data,indent=2),encoding="utf-8"); messagebox.showinfo("Exported",f"Saved: {p}")

if __name__=="__main__":
 root=tk.Tk(); App(root); root.mainloop()
