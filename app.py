import json, subprocess, sys
from pathlib import Path
from datetime import datetime
from PySide6.QtCore import Qt, QThread, Signal, QUrl
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import *

ROOT=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
SCANNER=ROOT/"scanner"/"scan.ps1"
GITHUB="https://github.com/64r3al/FACEIT-READY"
FACEIT="https://support.faceit.com/hc/en-us/articles/23117375791772-How-can-I-check-if-I-need-to-make-any-changes-to-my-PC-before-using-the-FACEIT-Anti-Cheat"
FAQ="https://support.faceit.com/hc/en-us/articles/23117181142556-Windows-Security-Requirements-FAQ"
IOMMU="https://support.faceit.com/hc/en-us/articles/19590307650588-Enabling-IOMMU-DMA-Protection"
BG="#080D14"; SIDE="#0B121C"; PANEL="#101A27"; PANEL2="#142232"; LINE="#203247"; WHITE="#E8F0F8"; MUTED="#8294A8"; GREEN="#56E2C2"; RED="#FF7188"; AMBER="#F2C66D"; BLUE="#73AFFF"
GUIDES={
"Windows":("Windows version","FACEIT's OS support policy can change. A local scan cannot see your account's enforcement wave.","Read the current FACEIT requirements. Do not reinstall Windows based on this result alone.",FAQ),
"TPM 2.0":("Trusted Platform Module","TPM 2.0 provides hardware-backed measurements used by the secure boot and attestation chain.","Open tpm.msc. Confirm the TPM is ready and Specification Version is 2.0. If absent, check your exact motherboard manual for Intel PTT or AMD fTPM. Do not change firmware settings blindly.",FACEIT),
"TPM Attestation":("TPM attestation readiness","FACEIT asks users to confirm TPM Attestation status in Windows TPM Management. A ready TPM does not prove attestation is ready.","Open tpm.msc and inspect Attestation status. Record the exact status or error; do not clear the TPM as a troubleshooting shortcut.",FACEIT),
"TPM Storage":("TPM storage readiness","FACEIT asks users to confirm TPM Storage status separately from TPM readiness.","Open tpm.msc and inspect Storage status. Do not clear, initialize or reset the TPM without official, hardware-specific guidance and a recovery plan.",FACEIT),
"System disk layout":("Windows system disk layout","UEFI boot and disk partition style are related but separate facts. Legacy/MBR conversions can create boot and recovery risks.","Review the reported partition style. Do not convert a disk as part of troubleshooting; verify backups, BitLocker recovery access and exact Microsoft instructions first.",FACEIT),
"BitLocker status":("BitLocker protection","Firmware changes can trigger BitLocker recovery. The scanner never reads or stores recovery keys.","Before any firmware change, make sure you personally can access your BitLocker recovery key. Never share it in a diagnostic report.",FAQ),
"UEFI":("UEFI boot mode","Secure Boot requires a supported UEFI boot configuration. Legacy boot and MBR disks can complicate conversion.","Open msinfo32 and check BIOS Mode. If Legacy, stop and verify the system disk layout before considering any conversion. Never run conversion commands blindly.",FACEIT),
"Secure Boot":("Secure Boot","Secure Boot verifies trusted boot components and is a core FACEIT security requirement.","In msinfo32, check Secure Boot State. If Off, first confirm UEFI mode and consult the exact motherboard instructions. Keep BitLocker recovery information available before firmware changes.",FACEIT),
"CPU virtualization":("CPU virtualization","Intel VT-x, VT-d, AMD SVM and AMD-Vi are distinct capabilities. One Windows flag cannot prove every firmware feature.","Check the CPU and motherboard manuals. Distinguish CPU virtualization from IOMMU. This app will not change BIOS settings.",IOMMU),
"VBS":("Virtualization-Based Security","VBS uses the Windows hypervisor to isolate security features. FACEIT pairs VBS with IOMMU for stronger DMA protection.","Review Windows Security and FACEIT guidance. A configured state is not the same as a running state. Do not enable hypervisor features automatically.",FAQ),
"Memory Integrity":("Memory Integrity / HVCI","Memory Integrity uses virtualization-based security to protect kernel-mode code integrity. It is related to, but not identical to, VBS.","Open Windows Security → Device security → Core isolation details. Review incompatible-driver warnings before changing anything. Do not remove drivers automatically.",FAQ),
"IOMMU / DMA":("IOMMU / Kernel DMA Protection","Windows capability signals do not prove that FACEIT's complete IOMMU enforcement condition is satisfied.","Find your exact motherboard model and verify Intel VT-d or AMD-Vi/IOMMU in its official manual. Treat UNKNOWN as unverified, not failed.",IOMMU),
"Motherboard":("Motherboard identification","The exact board model determines which firmware options and vendor instructions apply.","Verify the full model against the physical board or official vendor support page before following any BIOS guide.",GITHUB),
"BIOS":("BIOS / UEFI firmware","An older BIOS date alone does not mean an update is needed. Firmware updates carry risk if interrupted or mismatched.","Only consider an update when the vendor release notes identify a relevant fix for this exact board. Never flash firmware based only on age.",FAQ)}
class Scanner(QThread):
 success=Signal(dict); failure=Signal(str)
 def run(self):
  try:
   if not SCANNER.exists(): raise FileNotFoundError(str(SCANNER))
   p=subprocess.run(["powershell.exe","-NoLogo","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",str(SCANNER)],capture_output=True,text=True,timeout=100,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
   if p.returncode: raise RuntimeError((p.stderr or p.stdout or "Scanner failed")[-3000:])
   d=json.loads(p.stdout.strip())
   if d.get("schema_version")!=2: raise ValueError("Unsupported scanner report version")
   if not isinstance(d.get("checks"),dict): raise ValueError("Unexpected report format: checks must be an object")
   allowed={"PASS","FAIL","WARN","UNKNOWN","INFO"}
   for name,result in d["checks"].items():
    if not isinstance(result,dict) or result.get("status") not in allowed or not isinstance(result.get("detail"),str):
     raise ValueError(f"Invalid scanner result for {name}")
   self.success.emit(d)
  except Exception as e:self.failure.emit(str(e))
class Card(QFrame):
 def __init__(self): super().__init__(); self.setObjectName("card")
class App(QMainWindow):
 def __init__(self):
  super().__init__(); self.setWindowTitle("IVX FACEIT READY"); self.resize(1380,900); self.setMinimumSize(1080,720); self.data=None; self.scanner=None; self.selected=None; self.setStyleSheet(STYLE); self.build()
 def lbl(self,text,style=None):
  x=QLabel(text)
  if style:x.setObjectName(style)
  return x
 def heading(self,title,sub):
  w=QWidget(); v=QVBoxLayout(w); v.setContentsMargins(0,0,0,0); v.setSpacing(5); v.addWidget(self.lbl(title,"pageTitle")); t=self.lbl(sub,"subtitle"); t.setWordWrap(True); v.addWidget(t); return w
 def build(self):
  base=QWidget(); outer=QHBoxLayout(base); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0); self.setCentralWidget(base)
  side=QFrame(); side.setObjectName("sidebar"); side.setFixedWidth(244); sv=QVBoxLayout(side); sv.setContentsMargins(18,24,18,18); sv.setSpacing(8); sv.addWidget(self.lbl("IVX.","brand")); sv.addWidget(self.lbl("FACEIT READY","brandSub")); sv.addSpacing(28); sv.addWidget(self.lbl("WORKSPACE","eyebrow")); self.nav=[]
  for i,(ico,name) in enumerate([("◈","Overview"),("▦","Security checks"),("⌁","Fix guidance"),("⇧","Export diagnostics")]):
   b=QPushButton(f"{ico}    {name}"); b.setObjectName("nav"); b.setCheckable(True); b.clicked.connect(lambda _,n=i:self.go(n)); sv.addWidget(b); self.nav.append(b)
  sv.addStretch(); safe=Card(); q=QVBoxLayout(safe); q.addWidget(self.lbl("●  READ-ONLY MODE","greenTag")); q.addWidget(QLabel("No BIOS edits\nNo registry changes\nNo driver installs\nNo automatic fixes")); sv.addWidget(safe); gh=QPushButton("↗  View GitHub project"); gh.setObjectName("ghost"); gh.clicked.connect(lambda:self.url(GITHUB)); sv.addWidget(gh); sv.addWidget(self.lbl("DESIGNED & BUILT BY IVX\nIndependent community tool","credit")); outer.addWidget(side)
  main=QWidget(); mv=QVBoxLayout(main); mv.setContentsMargins(30,24,30,24); mv.setSpacing(17); top=QHBoxLayout(); self.crumb=self.lbl("WORKSPACE  /  OVERVIEW","eyebrow"); top.addWidget(self.crumb); top.addStretch(); self.connection=self.lbl("●  LOCAL SCAN • NOT CONNECTED","pill"); top.addWidget(self.connection); mv.addLayout(top); self.stack=QStackedWidget()
  for fn in [self.overview,self.checks,self.guidance,self.exports]: self.stack.addWidget(fn())
  mv.addWidget(self.stack,1); outer.addWidget(main,1)
 def overview(self):
  p=QWidget(); v=QVBoxLayout(p); v.setContentsMargins(0,0,0,0); v.setSpacing(17); v.addWidget(self.heading("Your system. Clearly understood.","A careful compatibility review for FACEIT Anti-Cheat. Scan locally, understand every result, and decide what to do next."))
  hero=Card(); h=QHBoxLayout(hero); h.setContentsMargins(25,23,25,23); left=QVBoxLayout(); left.addWidget(self.lbl("IVX SYSTEM INTELLIGENCE  /  WINDOWS","greenTag")); left.addWidget(self.lbl("Know before\nyou change anything.","heroTitle")); desc=self.lbl("Inspect security settings and hardware evidence without modifying your PC.","subtitle"); desc.setWordWrap(True); left.addWidget(desc); self.scan=QPushButton("▶   Run full diagnostic"); self.scan.setObjectName("primary"); self.scan.clicked.connect(self.start); left.addSpacing(12); left.addWidget(self.scan,0,Qt.AlignLeft); h.addLayout(left,1); art=self.lbl("I V X\n────────\nSYSTEM\nCHECK","art"); art.setAlignment(Qt.AlignCenter); h.addWidget(art); v.addWidget(hero)
  grid=QGridLayout(); grid.setSpacing(12); self.stats={}
  for i,(key,name) in enumerate([("PASS","Verified"),("FAIL","Issues"),("WARN","Review"),("UNKNOWN","Unknown")]):
   c=Card(); cv=QVBoxLayout(c); cv.setContentsMargins(17,15,17,15); cv.addWidget(self.lbl(name.upper(),"eyebrow")); val=self.lbl("—","stat"); cv.addWidget(val); self.stats[key]=val; grid.addWidget(c,0,i)
  v.addLayout(grid); row=QHBoxLayout(); a=Card(); av=QVBoxLayout(a); av.setContentsMargins(18,18,18,18); av.addWidget(self.lbl("SCAN SUMMARY","eyebrow")); self.summary=QLabel("No scan has been run yet.\n\nYour first scan checks Windows, TPM 2.0, UEFI, Secure Boot, virtualization, VBS, Memory Integrity, IOMMU evidence, motherboard and BIOS."); self.summary.setWordWrap(True); self.summary.setObjectName("body"); av.addWidget(self.summary); self.timestamp=self.lbl("LAST SCAN  /  NEVER","eyebrow"); av.addStretch(); av.addWidget(self.timestamp); row.addWidget(a,3)
  b=Card(); bv=QVBoxLayout(b); bv.setContentsMargins(18,18,18,18); bv.addWidget(self.lbl("QUICK ACTIONS","eyebrow"))
  for title,fn in [("Open Windows System Information",self.msinfo),("Open TPM management",self.tpm),("Read FACEIT requirements",lambda:self.url(FAQ))]:
   q=QPushButton("↗   "+title); q.setObjectName("action"); q.clicked.connect(fn); bv.addWidget(q)
  bv.addStretch(); row.addWidget(b,2); v.addLayout(row,1); return p
 def checks(self):
  p=QWidget(); v=QVBoxLayout(p); v.setContentsMargins(0,0,0,0); v.setSpacing(13); v.addWidget(self.heading("Security checks","Select a check to understand its result, confidence and safest next step.")); self.check_filter=QLineEdit(); self.check_filter.setPlaceholderText("Search checks by name, result or detail…"); self.check_filter.textChanged.connect(self.filter_checks); v.addWidget(self.check_filter); split=QSplitter()
  self.table=QTableWidget(0,3); self.table.setHorizontalHeaderLabels(["CHECK","RESULT","DETAIL"]); self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeToContents); self.table.horizontalHeader().setSectionResizeMode(1,QHeaderView.ResizeToContents); self.table.horizontalHeader().setSectionResizeMode(2,QHeaderView.Stretch); self.table.verticalHeader().hide(); self.table.setSelectionBehavior(QAbstractItemView.SelectRows); self.table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.table.itemSelectionChanged.connect(self.select)
  detail=Card(); d=QVBoxLayout(detail); d.setContentsMargins(20,20,20,20); self.dt=self.lbl("Select a check","detailTitle"); self.ds=self.lbl("WAITING FOR SCAN","eyebrow"); self.dw=self.lbl("Choose an item in the table to inspect its meaning and recommended next step.","body"); self.dw.setWordWrap(True); self.dn=self.lbl("","body"); self.dn.setWordWrap(True); link=QPushButton("↗  Open official guidance"); link.setObjectName("ghost"); link.clicked.connect(self.open_guide); d.addWidget(self.dt); d.addWidget(self.ds); d.addSpacing(12); d.addWidget(self.lbl("WHAT THIS MEANS","eyebrow")); d.addWidget(self.dw); d.addSpacing(10); d.addWidget(self.lbl("SAFEST NEXT STEP","eyebrow")); d.addWidget(self.dn); d.addStretch(); d.addWidget(link); split.addWidget(self.table); split.addWidget(detail); split.setSizes([650,430]); v.addWidget(split,1); v.addWidget(self.lbl("IMPORTANT  •  UNKNOWN IS NOT A FAILURE. IOMMU MAY REQUIRE MOTHERBOARD-MANUAL VERIFICATION.","note")); return p
 def guidance(self):
  p=QWidget(); v=QVBoxLayout(p); v.setContentsMargins(0,0,0,0); v.setSpacing(15); v.addWidget(self.heading("Fix guidance","No one-click BIOS changes. Get a safe, hardware-specific plan before touching firmware or security settings."))
  c=Card(); cv=QVBoxLayout(c); cv.setContentsMargins(19,17,19,17); cv.addWidget(self.lbl("⚠  STOP BEFORE CHANGING BIOS SETTINGS","warnTitle")); cv.addWidget(QLabel("A wrong firmware change can make Windows unbootable or trigger recovery. This tool only explains and links to official guidance. It never applies a fix.")); v.addWidget(c)
  items=[("01","Confirm the exact motherboard","Verify the detected model against the physical board or vendor support page."),("02","Check boot mode and disk layout","UEFI and Secure Boot depend on the existing boot configuration. Never convert MBR to GPT blindly."),("03","Review TPM and Secure Boot","Use Windows status tools first. Keep BitLocker recovery information available before firmware changes."),("04","Verify VT-d / AMD-Vi / IOMMU","Check the exact board manual. CPU virtualization and IOMMU are not interchangeable."),("05","Change one thing at a time","Only follow vendor instructions matching your hardware. Record original settings."),("06","Re-scan and validate","Check the exact FACEIT error. A local scan cannot see account-specific enforcement.")]
  grid=QGridLayout(); grid.setSpacing(12)
  for i,(num,title,body) in enumerate(items):
   c=Card(); cv=QVBoxLayout(c); cv.setContentsMargins(16,15,16,15); cv.addWidget(self.lbl(num,"greenTag")); cv.addWidget(self.lbl(title,"cardTitle")); x=QLabel(body); x.setObjectName("body"); x.setWordWrap(True); cv.addWidget(x); grid.addWidget(c,i//2,i%2)
  v.addLayout(grid,1); row=QHBoxLayout()
  for name,url in [("FACEIT setup guide",FACEIT),("Security FAQ",FAQ),("IOMMU / DMA guide",IOMMU)]:
   b=QPushButton("↗  "+name); b.setObjectName("action"); b.clicked.connect(lambda _,u=url:self.url(u)); row.addWidget(b)
  v.addLayout(row); return p
 def exports(self):
  p=QWidget(); v=QVBoxLayout(p); v.setContentsMargins(0,0,0,0); v.setSpacing(14); v.addWidget(self.heading("Export diagnostics","Create a local report, review what it contains, then choose whether to share it with your AI assistant or support person."))
  c=Card(); cv=QVBoxLayout(c); cv.setContentsMargins(19,17,19,17); cv.addWidget(self.lbl("YOUR DATA STAYS YOURS","greenTag")); cv.addWidget(QLabel("Nothing uploads automatically. Reports may include computer name, Windows version, CPU, motherboard, BIOS details and security state. Review before sharing.")); v.addWidget(c)
  self.redact=QCheckBox("Redact computer name and hardware identifiers in exports (recommended)"); self.redact.setChecked(True); self.redact.stateChanged.connect(self.refresh_preview); v.addWidget(self.redact); self.preview=QTextEdit(); self.preview.setReadOnly(True); self.preview.setPlaceholderText("Run a scan to preview your report."); v.addWidget(self.preview,1); row=QHBoxLayout(); self.export_buttons=[]
  for text,fn,obj in [("↓  Export JSON",lambda:self.export("json"),"primary"),("↓  Export AI handoff (.md)",lambda:self.export("md"),"action"),("Copy AI prompt",self.copy_prompt,"action"),("Open ChatGPT",lambda:self.url("https://chatgpt.com/"),"ghost")]:
   b=QPushButton(text); b.setObjectName(obj); b.clicked.connect(fn); b.setEnabled(False); self.export_buttons.append(b); row.addWidget(b)
  v.addLayout(row); note=self.lbl("AI HANDOFF  /  Export the Markdown file, open your preferred AI, attach it yourself, and ask for step-by-step help. This app does not connect to or upload to an AI service.","note"); note.setWordWrap(True); v.addWidget(note); return p
 def go(self,n):
  self.stack.setCurrentIndex(n)
  for i,b in enumerate(self.nav):b.setChecked(i==n)
  self.crumb.setText("WORKSPACE  /  "+["OVERVIEW","SECURITY CHECKS","FIX GUIDANCE","EXPORT DIAGNOSTICS"][n])
 def start(self):
  if self.scanner and self.scanner.isRunning():return
  self.scan.setEnabled(False); self.scan.setText("SCANNING  •  PLEASE WAIT"); self.connection.setText("●  SCAN IN PROGRESS"); self.scanner=Scanner(); self.scanner.success.connect(self.scanned); self.scanner.failure.connect(self.failed); self.scanner.start()
 def scanned(self,data):
  self.data=data; self.scan.setEnabled(True); self.scan.setText("↻   Run scan again"); self.connection.setText("●  LOCAL SCAN COMPLETE"); checks=data.get("checks",{}); counts={s:sum(1 for x in checks.values() if x.get("status")==s) for s in ["PASS","FAIL","WARN","UNKNOWN","INFO"]}
  for k,val in counts.items():
   if k in self.stats:self.stats[k].setText(str(val))
  self.summary.setText(f"{len(checks)} checks returned.\n\n{counts['PASS']} verified  •  {counts['FAIL']} issues  •  {counts['WARN']} review  •  {counts['UNKNOWN']} unknown  •  {counts['INFO']} informational.\n\nLocal estimate only; not FACEIT approval.")
  self.timestamp.setText("LAST SCAN  /  "+str(data.get("generated",datetime.now().isoformat()))); self.table.setRowCount(0)
  for name in checks.keys():
   x=checks.get(name)
   if not x:continue
   r=self.table.rowCount(); self.table.insertRow(r)
   for col,val in enumerate([name,x.get("status","UNKNOWN"),x.get("detail","")]):
    item=QTableWidgetItem(str(val))
    if col==1:item.setForeground(QColor(self.color(str(val))))
    self.table.setItem(r,col,item)
   self.table.setRowHeight(r,45)
  if self.table.rowCount():self.table.selectRow(0)
  self.preview.setPlainText(self.markdown())
  for b in self.export_buttons:b.setEnabled(True)
  self.go(0)
 def failed(self,msg):
  self.scan.setEnabled(True); self.scan.setText("▶   Retry diagnostic"); self.connection.setText("●  SCAN ERROR"); QMessageBox.critical(self,"Diagnostic could not finish",msg)
 def color(self,s):return {"PASS":GREEN,"FAIL":RED,"WARN":AMBER,"UNKNOWN":MUTED,"INFO":BLUE}.get(s,MUTED)
 def filter_checks(self,text):
  query=text.strip().casefold()
  for row in range(self.table.rowCount()):
   haystack=" ".join(self.table.item(row,col).text() if self.table.item(row,col) else "" for col in range(self.table.columnCount())).casefold()
   self.table.setRowHidden(row,bool(query) and query not in haystack)
 def select(self):
  r=self.table.currentRow()
  if r<0:return
  name=self.table.item(r,0).text(); self.selected=name; result=self.data["checks"].get(name,{}); title,what,nextstep,url=GUIDES.get(name,(name,"No explanation available.","Read official guidance.",FAQ)); self.dt.setText(title); self.ds.setText(result.get("status","UNKNOWN")+"  /  "+result.get("detail","")); self.ds.setStyleSheet("color:"+self.color(result.get("status","UNKNOWN"))); self.dw.setText(what); self.dn.setText(nextstep)
 def open_guide(self):
  if self.selected:self.url(GUIDES.get(self.selected,("","","",FAQ))[3])
 def report_data(self):
  if not self.data:return {}
  d=json.loads(json.dumps(self.data))
  if hasattr(self,"redact") and self.redact.isChecked():
   for key in ["Computer","CPU","Motherboard","BIOSVersion","BIOSDate","SystemDisk"]:
    if key in d.get("system",{}):d["system"][key]="[REDACTED]"
  return d
 def refresh_preview(self):
  if self.data and hasattr(self,"preview"):self.preview.setPlainText(self.markdown())
 def markdown(self):
  if not self.data:return ""
  d=self.report_data(); lines=["# IVX FACEIT READY — Diagnostic handoff","",f"Generated: {d.get('generated','Unknown')}","","> Local diagnostic estimate only, not FACEIT approval. Unknown results are not failures. Review privacy-sensitive fields before sharing.","","## System"]
  for k,val in d.get("system",{}).items():lines.append(f"- **{k}:** {val}")
  lines+=["","## Checks"]
  for k,val in d.get("checks",{}).items():lines.append(f"- **{k} — {val.get('status','UNKNOWN')}:** {val.get('detail','')}")
  lines+=["","## Scanner limitations"]
  for item in d.get("limitations",[]):lines.append(f"- {item}")
  lines+=["","## Safe AI request","Explain this report in plain language. Separate confirmed failures from warnings and unknowns. Give me safe, hardware-specific next steps. Do not recommend registry edits, driver removal, firmware flashing, boot conversion or BIOS changes without verifying exact hardware and official instructions. Identify findings that require FACEIT confirmation.","",f"- FACEIT setup: {FACEIT}",f"- FACEIT FAQ: {FAQ}",f"- IOMMU / DMA: {IOMMU}",f"- Project: {GITHUB}","","Created by IVX."]
  return "\n".join(lines)
 def export(self,kind):
  if not self.data:return
  ext="json" if kind=="json" else "md"; path,_=QFileDialog.getSaveFileName(self,"Save diagnostic report",f"IVX_FACEIT_READY_{datetime.now():%Y%m%d_%H%M}.{ext}","JSON (*.json)" if ext=="json" else "Markdown (*.md)")
  if not path:return
  try:
   Path(path).write_text(json.dumps(self.report_data(),indent=2,ensure_ascii=False) if ext=="json" else self.markdown(),encoding="utf-8"); QMessageBox.information(self,"Exported","Saved locally. Review the report before sharing.")
  except Exception as e:QMessageBox.critical(self,"Export failed",str(e))
 def copy_prompt(self):
  QApplication.clipboard().setText("I am sharing my IVX FACEIT READY diagnostic report. Explain each finding safely, distinguish PASS/FAIL/WARN/UNKNOWN, and give hardware-specific next steps. Do not recommend risky changes without verifying exact hardware and official instructions."); QMessageBox.information(self,"Copied","Prompt copied. Attach the exported report yourself.")
 def url(self,u):QDesktopServices.openUrl(QUrl(u))
 def msinfo(self):subprocess.Popen(["msinfo32.exe"],creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 def tpm(self):subprocess.Popen(["tpm.msc"],creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
STYLE=f"""
QMainWindow,QWidget{{background:{BG};color:{WHITE};font-family:'Segoe UI';font-size:13px}}
QFrame#sidebar{{background:{SIDE};border-right:1px solid {LINE}}}
QFrame#card{{background:{PANEL};border:1px solid {LINE};border-radius:13px}}
QLabel#brand{{font-size:35px;font-weight:900;letter-spacing:2px}}
QLabel#brandSub{{color:{MUTED};font-size:10px;font-weight:800;letter-spacing:3px}}
QLabel#eyebrow,QLabel#greenTag{{font-size:10px;font-weight:800;letter-spacing:1.4px;color:{MUTED}}}
QLabel#greenTag{{color:{GREEN}}}
QLabel#pageTitle{{font-size:27px;font-weight:750}}
QLabel#subtitle{{color:{MUTED};font-size:13px}}
QLabel#heroTitle{{font-size:34px;font-weight:850}}
QLabel#art{{color:{GREEN};font-family:Consolas;font-size:24px;font-weight:800;border:1px solid {LINE};border-radius:12px;padding:24px;min-width:190px}}
QLabel#stat{{font-size:28px;font-weight:850}}
QLabel#body{{color:#B5C3D1;font-size:12px}}
QLabel#detailTitle{{font-size:21px;font-weight:750}}
QLabel#pill{{color:{GREEN};background:#102A29;border:1px solid #24534D;border-radius:12px;padding:8px 12px;font-size:10px;font-weight:800}}
QLabel#credit{{color:{MUTED};font-size:10px;padding-top:10px}}
QLabel#note{{color:{AMBER};background:#241F16;border:1px solid #55462A;border-radius:9px;padding:12px;font-size:11px}}
QLabel#warnTitle{{color:{AMBER};font-weight:850;font-size:14px}}
QLabel#cardTitle{{font-size:14px;font-weight:750}}
QPushButton{{border:0;border-radius:8px;padding:11px 13px;text-align:left;font-weight:650}}
QPushButton#nav{{color:{MUTED};background:transparent;padding:13px 12px}}
QPushButton#nav:hover{{background:{PANEL2};color:{WHITE}}}
QPushButton#nav:checked{{color:{GREEN};background:#102A29;border:1px solid #24534D}}
QPushButton#primary{{color:#071713;background:{GREEN};padding:13px 18px;font-weight:850}}
QPushButton#primary:hover{{background:#7CF0D6}}
QPushButton#primary:disabled{{background:#345B55;color:#A0BDB7}}
QPushButton#action{{color:{WHITE};background:{PANEL2};border:1px solid {LINE}}}
QPushButton#action:hover,QPushButton#ghost:hover{{border:1px solid {GREEN};color:{GREEN}}}
QPushButton#ghost{{color:{MUTED};background:transparent;border:1px solid {LINE}}}
QTableWidget{{background:{PANEL};border:1px solid {LINE};border-radius:10px;gridline-color:{LINE};selection-background-color:#173A3A;selection-color:{WHITE}}}
QHeaderView::section{{background:{PANEL2};color:{MUTED};padding:11px;border:0;font-size:10px;font-weight:800}}
QTableWidget::item{{padding:8px;border-bottom:1px solid {LINE}}}
QTextEdit{{background:{PANEL};color:{WHITE};border:1px solid {LINE};border-radius:10px;padding:15px;font-family:Consolas;font-size:11px}}
QSplitter::handle{{background:{BG};width:8px}}
"""
if __name__=="__main__":
 app=QApplication(sys.argv); app.setApplicationName("IVX FACEIT READY"); app.setFont(QFont("Segoe UI",10)); window=App(); window.show(); sys.exit(app.exec())
