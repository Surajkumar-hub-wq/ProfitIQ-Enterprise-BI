"""Experimental unattended Power BI Desktop export on an interactive Windows runner.
Fails closed: does not fabricate a PBIX or report successful DAX validation without output.
"""
from pathlib import Path
import json, os, subprocess, time, zipfile
import pyautogui as gui
from pywinauto import Desktop

ROOT=Path.cwd()
OUT=ROOT/"native"/"ProfitIQ.pbix"
DIAG=ROOT/"desktop-evidence"
DIAG.mkdir(exist_ok=True)
EXE=Path(os.environ["PBI_EXE"])
DESKTOP=Desktop(backend="uia")
gui.FAILSAFE=True

def capture(name):
    try:
        gui.screenshot().save(DIAG/f"{name}.png")
    except Exception as e:
        print("Screenshot unavailable",e)
    try:
        lines=[]
        for w in DESKTOP.windows():
            if "power bi" in w.window_text().lower() or "profitiq" in w.window_text().lower():
                lines.append(f"WINDOW {w.window_text()!r}")
                for c in w.descendants():
                    try:
                        n=c.window_text()
                        if n:
                            lines.append(f"{c.element_info.control_type}: {n}")
                    except Exception:
                        pass
        (DIAG/f"{name}.txt").write_text("\n".join(lines),encoding="utf-8")
        print("\n".join(lines[:120]),flush=True)
    except Exception as e:
        print("UI diagnostics failed",e,flush=True)

def window(timeout=120):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        for w in DESKTOP.windows():
            name=w.window_text().lower()
            if "power bi" in name or "profitiq" in name:
                try:
                    issues=[d for d in w.descendants(control_type="Window") if d.window_text().strip().lower()=="issues were found"]
                except Exception:
                    issues=[]
                if issues:
                    capture("desktop_model_error")
                    raise RuntimeError("Power BI Desktop reported model/project issues; see screenshot and UI diagnostic text.")
            if "profitiq" in name and (name.strip()=="profitiq" or "power bi" in name):
                return w
        time.sleep(3)
    capture("missing_report_window")
    raise RuntimeError("No ProfitIQ Desktop window found")

def find(w, names, types=("Button","MenuItem","Hyperlink","Text","TabItem")):
    target={n.lower() for n in names}
    for c in w.descendants():
        try:
            if c.element_info.control_type in types and c.window_text().strip().lower() in target and c.is_visible() and c.is_enabled():
                return c
        except Exception:
            pass

def click(w, names, required=True):
    c=find(w,names)
    if not c:
        if required:
            capture("missing_control")
            raise RuntimeError(f"Control not found: {names}")
        return False
    print("Click",c.window_text(),flush=True)
    try:
        c.invoke()
    except Exception:
        c.click_input()
    return True

def wait_for_dax(name, seconds=180):
    until=time.monotonic()+seconds
    last=""
    while time.monotonic()<until:
        result=subprocess.run(["powershell.exe","-NoProfile","-File",str(ROOT/"scripts"/"verify-desktop-model.ps1")],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=75)
        last=result.stdout+"\n"+result.stderr
        if result.returncode!=0:
            print("DAX being retried:",last[-1000:],flush=True)
        if result.returncode==0:
            (DIAG/f"{name}.json").write_text(result.stdout,encoding="utf-8")
            print(result.stdout,flush=True)
            return
        time.sleep(10)
    print(last,flush=True)
    capture(name+"_failed")
    raise RuntimeError("Desktop DAX reconciliation did not pass")

def main():
    print("Screen",gui.size(),flush=True)
    if gui.size().width<1024 or gui.size().height<768:
        raise RuntimeError("Runner desktop resolution insufficient")
    model=ROOT/"native"/"ProfitIQ.SemanticModel"/"model.bim"
    obj=json.loads(model.read_text(encoding="utf-8"))
    for x in obj["model"]["expressions"]:
        if x["name"]=="DataFolder":
            x["expression"]=json.dumps((ROOT/"data").as_posix())+' meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    model.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
    subprocess.Popen([str(EXE),str(ROOT/"native"/"ProfitIQ.pbip")])
    w=window()
    try:
        w.maximize()
        w.set_focus()
    except Exception: pass
    time.sleep(18)
    capture("opened_project")
    # The first-open screen may offer Apply changes; choose only exact named controls.
    click(w,["Apply changes"],required=False)
    time.sleep(5)
    if click(w,["Refresh now"],required=False):
        # Desktop can display separate relationship and data-refresh banners.
        time.sleep(15)
        if click(w,["Refresh now"],required=False):
            time.sleep(20)
    else:
        if not click(w,["Refresh"],required=False):
            click(w,["Home"],required=False)
            time.sleep(2)
            click(w,["Refresh"])
    time.sleep(12)
    # The data/relationship refresh can leave a separate pending-query banner.
    if click(window(),["Apply changes"],required=False):
        time.sleep(25)
    capture("refresh_requested")
    wait_for_dax("before_save",240)
    w=window()
    w.set_focus()
    capture("before_save")
    # Save As via the File menu; F12 is a fallback only if the menu is not exposed.
    if click(w,["File"],required=False):
        time.sleep(3)
        if not click(w,["Save as","Save As"],required=False):
            gui.press("esc")
            gui.press("f12")
    else:
        gui.press("f12")
    time.sleep(5)
    capture("save_dialog")
    # Windows common file dialog, using the filename field. Never create a ZIP masquerading as PBIX.
    dlg=None
    for candidate in DESKTOP.windows():
        if "save as" in candidate.window_text().lower():
            dlg=candidate
            break
    if dlg is None:
        # Power BI may use an embedded Save As screen with Browse.
        if click(w,["Browse","Browse this PC"],required=False):
            time.sleep(4)
            dlg=next((d for d in DESKTOP.windows() if "save as" in d.window_text().lower()),None)
    if dlg is None:
        raise RuntimeError("Native Save As dialog not located")
    edits=[c for c in dlg.descendants(control_type="Edit") if c.is_visible()]
    if not edits:
        raise RuntimeError("Save As filename field missing")
    edit=next((c for c in edits if "file name" in c.window_text().lower() or c.element_info.automation_id=="1001"), edits[-1])
    edit.set_edit_text(str(OUT))
    combos=[c for c in dlg.descendants(control_type="ComboBox") if c.is_visible()]
    for combo in combos:
        try:
            opts=combo.texts()
            match=next((s for s in opts if ".pbix" in s.lower()),None)
            if match:
                combo.select(match)
                break
        except Exception: pass
    click(dlg,["Save"])
    until=time.monotonic()+120
    while time.monotonic()<until:
        if OUT.exists() and OUT.stat().st_size>10000:
            time.sleep(8)
            try:
                with zipfile.ZipFile(OUT) as z:
                    if "DataModel" in z.namelist() and z.getinfo("DataModel").file_size>0 and not z.testzip():
                        break
            except (OSError,zipfile.BadZipFile): pass
        time.sleep(3)
    else:
        raise RuntimeError("No genuine PBIX with embedded DataModel was saved")
    capture("saved_pbix")
    # Close the report; wait for its local Analysis Services process to exit fully.
    w=window()
    w.close()
    until=time.monotonic()+60
    while time.monotonic()<until:
        if not any("profitiq" in w.window_text().lower() for w in DESKTOP.windows()):
            break
        time.sleep(2)
    else:
        raise RuntimeError("Original report window did not close; cannot independently verify reopen")
    time.sleep(5)
    # Re-open saved PBIX and independently repeat DAX checks.
    subprocess.Popen([str(EXE),str(OUT)])
    window()
    time.sleep(15)
    capture("reopened_pbix")
    wait_for_dax("after_reopen",180)
    print("Native PBIX saved and re-opened; embedded model and reconciliation verified.",flush=True)

if __name__=="__main__":
    try:
        main()
    except Exception:
        capture("failure")
        raise
