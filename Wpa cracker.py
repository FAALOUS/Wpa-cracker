#!/usr/bin/env python3
"""
WPA Cracker - أداة بسيطة لاختبار ملفات .cap باستخدام Aircrack-ng
الاستخدام: python3 wpa_cracker.py
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# ألوان الطرفية
R = "\033[91m"   # أحمر
G = "\033[92m"   # أخضر
Y = "\033[93m"   # أصفر
B = "\033[94m"   # أزرق
C = "\033[96m"   # سماوي
W = "\033[97m"   # أبيض
BOLD = "\033[1m"
RESET = "\033[0m"

BANNER = f"""
{C}{BOLD}
 ██╗    ██╗██████╗  █████╗      ██████╗██████╗  █████╗  ██████╗██╗  ██╗███████╗██████╗ 
 ██║    ██║██╔══██╗██╔══██╗    ██╔════╝██╔══██╗██╔══██╗██╔════╝██║ ██╔╝██╔════╝██╔══██╗
 ██║ █╗ ██║██████╔╝███████║    ██║     ██████╔╝███████║██║     █████╔╝ █████╗  ██████╔╝
 ██║███╗██║██╔═══╝ ██╔══██║    ██║     ██╔══██╗██╔══██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗
 ╚███╔███╔╝██║     ██║  ██║    ╚██████╗██║  ██║██║  ██║╚██████╗██║  ██╗███████╗██║  ██║
  ╚══╝╚══╝ ╚═╝     ╚═╝  ╚═╝     ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{RESET}
{Y}        أداة اختبار WPA/WPA2 | للاستخدام على شبكتك الخاصة فقط{RESET}
{B}        ─────────────────────────────────────────────────────{RESET}
"""

def clear():
    os.system("clear")

def check_aircrack():
    """التحقق من تثبيت aircrack-ng"""
    if shutil.which("aircrack-ng") is None:
        print(f"\n{R}[✗] aircrack-ng غير مثبت!{RESET}")
        print(f"{Y}[*] لتثبيته على Manjaro:{RESET}")
        print(f"    {W}sudo pacman -S aircrack-ng{RESET}\n")
        sys.exit(1)
    print(f"{G}[✓] aircrack-ng متوفر{RESET}")

def get_cap_file():
    """طلب مسار ملف .cap"""
    print(f"\n{B}[?] أدخل مسار ملف .cap:{RESET}")
    path = input(f"    {W}> {RESET}").strip().strip("'\"")
    
    if not path:
        print(f"{R}[✗] لم تدخل مساراً!{RESET}")
        return None
    
    cap_path = Path(path)
    
    if not cap_path.exists():
        print(f"{R}[✗] الملف غير موجود: {path}{RESET}")
        return None
    
    if cap_path.suffix.lower() != ".cap":
        print(f"{Y}[!] تحذير: الملف لا ينتهي بـ .cap — سيتم المحاولة على أي حال{RESET}")
    
    return str(cap_path.resolve())

def get_wordlist():
    """طلب مسار الـ Wordlist"""
    print(f"\n{B}[?] أدخل مسار ملف الـ Wordlist:{RESET}")
    print(f"{Y}    [*] قوائم شائعة:{RESET}")
    
    common = [
        "/usr/share/wordlists/rockyou.txt",
        "/usr/share/wordlists/wpa_rockyou.txt",
        "/usr/share/dict/words"
    ]
    
    found = []
    for w in common:
        if Path(w).exists():
            found.append(w)
            print(f"    {G}[✓] {w}{RESET}")
        else:
            print(f"    {R}[✗] {w} (غير موجود){RESET}")
    
    print()
    path = input(f"    {W}> {RESET}").strip().strip("'\"")
    
    if not path and found:
        path = found[0]
        print(f"{Y}[*] استخدام القائمة الافتراضية: {path}{RESET}")
    
    if not path:
        print(f"{R}[✗] لم تدخل مساراً للـ Wordlist!{RESET}")
        return None
    
    wl_path = Path(path)
    if not wl_path.exists():
        print(f"{R}[✗] الملف غير موجود: {path}{RESET}")
        return None
    
    size = wl_path.stat().st_size / (1024 * 1024)
    print(f"{G}[✓] الـ Wordlist محملة | الحجم: {size:.1f} MB{RESET}")
    return str(wl_path.resolve())

def get_bssid(cap_file):
    """استخراج قائمة الشبكات من ملف .cap"""
    print(f"\n{Y}[*] جارِ قراءة الشبكات في الملف...{RESET}")
    
    try:
        result = subprocess.run(
            ["aircrack-ng", cap_file],
            capture_output=True, text=True, timeout=15
        )
        output = result.stdout + result.stderr
        
        lines = []
        capture = False
        for line in output.splitlines():
            if "BSSID" in line and "ESSID" in line:
                capture = True
            if capture:
                lines.append(line)
            if capture and line.strip() == "":
                break
        
        if lines:
            print(f"\n{C}{'─'*55}{RESET}")
            for line in lines:
                print(f"  {W}{line}{RESET}")
            print(f"{C}{'─'*55}{RESET}")
            
            print(f"\n{B}[?] أدخل رقم الشبكة المستهدفة (أو Enter لاستهداف الكل):{RESET}")
            num = input(f"    {W}> {RESET}").strip()
            return num if num.isdigit() else None
        else:
            print(f"{Y}[!] لم يتم العثور على قائمة شبكات — سيتم استهداف الكل{RESET}")
            return None
            
    except subprocess.TimeoutExpired:
        print(f"{Y}[!] انتهت المهلة — سيتم استهداف الكل{RESET}")
        return None
    except Exception as e:
        print(f"{R}[✗] خطأ: {e}{RESET}")
        return None

def run_crack(cap_file, wordlist, network_num=None):
    """تشغيل aircrack-ng"""
    cmd = ["aircrack-ng", cap_file, "-w", wordlist]
    
    if network_num:
        cmd.extend(["-n", network_num])  # رقم الشبكة للاختيار التلقائي
    
    print(f"\n{C}{'─'*55}{RESET}")
    print(f"{Y}[*] الأمر المُنفَّذ:{RESET}")
    print(f"    {W}{' '.join(cmd)}{RESET}")
    print(f"{C}{'─'*55}{RESET}")
    print(f"{G}[*] جارِ الاختبار... اضغط {BOLD}Ctrl+C{RESET}{G} للإيقاف{RESET}\n")
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print(f"\n{Y}[!] تم الإيقاف من قِبل المستخدم{RESET}")

def main():
    clear()
    print(BANNER)
    
    # التحقق من aircrack-ng
    check_aircrack()
    
    # الحصول على ملف .cap
    cap_file = get_cap_file()
    if not cap_file:
        sys.exit(1)
    
    # الحصول على wordlist
    wordlist = get_wordlist()
    if not wordlist:
        sys.exit(1)
    
    # قراءة الشبكات واختيار الهدف
    network_num = get_bssid(cap_file)
    
    # تأكيد البدء
    print(f"\n{B}{'─'*55}{RESET}")
    print(f"{W}  ملف CAP  : {G}{cap_file}{RESET}")
    print(f"{W}  Wordlist : {G}{wordlist}{RESET}")
    print(f"{W}  الشبكة   : {G}{'رقم ' + network_num if network_num else 'الكل'}{RESET}")
    print(f"{B}{'─'*55}{RESET}")
    
    print(f"\n{Y}[?] هل تريد البدء؟ (y/n):{RESET}")
    confirm = input(f"    {W}> {RESET}").strip().lower()
    
    if confirm in ("y", "yes", "نعم", ""):
        run_crack(cap_file, wordlist, network_num)
    else:
        print(f"\n{Y}[!] تم الإلغاء.{RESET}\n")

if __name__ == "__main__":
    main()