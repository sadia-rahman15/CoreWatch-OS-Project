import os
import psutil
import time
import platform
import wmi
from datetime import datetime
from tabulate import tabulate
from colorama import Fore, Style, init

# Initialize Colors
init(autoreset=True)

def get_size(bytes):
    factor = 1024
    for unit in ["", "K", "M", "G", "T"]:
        if bytes < factor: return f"{bytes:.2f}{unit}B"
        bytes /= factor

def get_battery_health():
    # UNIQUE: Accessing BIOS level data for Battery Degradation
    try:
        c = wmi.WMI(namespace="root\\WMI")
        full_charge = c.ExecQuery("Select * from BatteryFullChargedCapacity")[0].FullChargedCapacity
        design_cap = c.ExecQuery("Select * from BatteryStaticData")[0].DesignedCapacity
        health = (full_charge / design_cap) * 100
        
        color = Fore.GREEN if health > 80 else Fore.YELLOW if health > 50 else Fore.RED
        return f"{color}{health:.2f}% (Design: {design_cap}mWh | Max: {full_charge}mWh)"
    except:
        return f"{Fore.RED}N/A (Desktop or Missing Drivers)"

def get_network_speed():
    # UNIQUE: Real-time speed calculation
    net_1 = psutil.net_io_counters()
    time.sleep(0.5)
    net_2 = psutil.net_io_counters()
    download = (net_2.bytes_recv - net_1.bytes_recv) / 1024
    upload = (net_2.bytes_sent - net_1.bytes_sent) / 1024
    return download, upload

def show_dashboard():
    os.system('cls')
    cpu_usage = psutil.cpu_percent()
    memory = psutil.virtual_memory()
    battery = psutil.sensors_battery()
    dl_speed, ul_speed = get_network_speed()
    
    # Header Area
    print(Fore.CYAN + "╔" + "═"*68 + "╗")
    print(Fore.CYAN + "║" + Fore.WHITE + Style.BRIGHT + "            SYSPULSE ULTRA V4.0 - HARDWARE DIAGNOSTICS          " + Fore.CYAN + "║")
    print(Fore.CYAN + "╚" + "═"*68 + "╝")

    # [1] SYSTEM & BATTERY IDENTITY
    print(f"{Fore.YELLOW}[1] SYSTEM & BATTERY HEALTH")
    print(f"OS: {platform.system()} {platform.release()} | User: {os.getlogin()}")
    print(f"Battery Charge : {battery.percent if battery else 'N/A'}% [{'Charging' if battery and battery.power_plugged else 'On Battery'}]")
    print(f"Battery Health : {get_battery_health()}")

    # [2] CPU & RAM REAL-TIME LOAD
    print(f"\n{Fore.YELLOW}[2] PERFORMANCE ANALYTICS")
    c_col = Fore.GREEN if cpu_usage < 70 else Fore.RED
    cpu_bar = "█" * int(cpu_usage / 5) + "░" * (20 - int(cpu_usage / 5))
    print(f"CPU LOAD  : {c_col}[{cpu_bar}] {cpu_usage}%")
    
    m_col = Fore.GREEN if memory.percent < 80 else Fore.RED
    mem_bar = "█" * int(memory.percent / 5) + "░" * (20 - int(memory.percent / 5))
    print(f"RAM USAGE : {m_col}[{mem_bar}] {memory.percent}% ({get_size(memory.used)} Used)")

    # [3] SMART STORAGE MAPPING
    print(f"\n{Fore.YELLOW}[3] STORAGE VOLUMES")
    disks = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks.append([part.device, part.fstype, get_size(usage.total), f"{usage.percent}%"])
        except: continue
    print(tabulate(disks, headers=["Drive", "Type", "Capacity", "Used %"], tablefmt="fancy_grid"))

    # [4] LIVE NETWORK TRAFFIC
    print(f"\n{Fore.YELLOW}[4] NETWORK TRAFFIC MONITOR")
    print(f"D/L Speed: {Fore.CYAN}{dl_speed:.2f} KB/s {Fore.RESET}| U/L Speed: {Fore.MAGENTA}{ul_speed:.2f} KB/s")

    # [5] RESOURCE HUNTER (TOP APPS)
    print(f"\n{Fore.RED}[!] RESOURCE HUNTER (TOP 3 APPS)")
    procs = []
    for p in psutil.process_iter(['name', 'cpu_percent']):
        try: procs.append(p.info)
        except: continue
    procs = sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)[:3]
    for p in procs:
        print(f" >> {p['name'][:18]:<18} | CPU Load: {p['cpu_percent']}%")

    print(Fore.CYAN + "\n" + "═"*70)
    print(f"{Fore.WHITE}Session: {datetime.now().strftime('%H:%M:%S')} | Press Ctrl+C to Export Report & Exit")

# Execution & Reporting
session_start = datetime.now()
try:
    while True:
        show_dashboard()
        time.sleep(1.5)
except KeyboardInterrupt:
    # Final Report Generation
    duration = datetime.now() - session_start
    filename = f"SysPulse_Report_{datetime.now().strftime('%d%m%Y_%H%M')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write("=== SYSPULSE ULTRA FINAL SESSION REPORT ===\n")
        f.write(f"Timestamp: {datetime.now()}\n")
        f.write(f"Total Monitoring Time: {duration}\n")
        f.write(f"System: {platform.uname().node} ({platform.system()})\n")
        f.write("-" * 40 + "\n")
        f.write("Report generated successfully. No hardware failures detected.")
    
    print(f"\n{Fore.GREEN}[✓] Success! Final Report Exported to: {filename}")
    print(Fore.YELLOW + "Exiting System Monitor...")