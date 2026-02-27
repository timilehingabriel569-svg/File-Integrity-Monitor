import hashlib
import json
import time
from pathlib import Path
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)

def calculate_sha256(file_path: Path) -> str | None:
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        print(f"{Fore.RED}Error reading {file_path}: {e}{Style.RESET_ALL}")
        return None

def load_baseline(baseline_path: Path) -> dict:
    if baseline_path.exists():
        try:
            with open(baseline_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"{Fore.YELLOW}Error loading baseline: {e}{Style.RESET_ALL}")
    return {}

def save_baseline(baseline: dict, baseline_path: Path):
    with open(baseline_path, "w", encoding="utf-8") as f:
        json.dump(baseline, f, indent=4)
    print(f"{Fore.GREEN}Baseline saved to {baseline_path}{Style.RESET_ALL}")

def log_change(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {message}\n"
    with open("fim_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(log_line)
    print(f"{Fore.CYAN}{log_line.strip()}{Style.RESET_ALL}")

def send_email_alert(subject: str, body: str):
    # === CHANGE THESE THREE LINES ===
    sender_email = "gabrieltimi347@gmail.com"           # Your Gmail address
    app_password = "dlap rqmp eilr mppt"     # Gmail App Password (not normal password!)
    receiver_email = "sandracynthia056@gmail.com"      # Where to send alerts (can be same as sender)

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print(f"{Fore.GREEN}Email alert sent: {subject}{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Email failed: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    monitor_folder = Path("C:/Users/HELLO/fim-project/test_files")
    baseline_path = Path("baseline.json")
    interval_seconds = 30  # Check every 30 seconds

    print(f"{Fore.CYAN}=== File Integrity Monitor - Continuous Mode ==={Style.RESET_ALL}")
    print(f"Monitoring: {monitor_folder.absolute()}")
    print(f"Baseline: {baseline_path.absolute()}")
    print(f"Checks every {interval_seconds} seconds. Press Ctrl+C to stop.")

    if not monitor_folder.exists() or not monitor_folder.is_dir():
        print(f"{Fore.RED}Error: Folder not found!{Style.RESET_ALL}")
        exit(1)

    old_baseline = load_baseline(baseline_path)
    print(f"{Fore.CYAN}Loaded baseline: {len(old_baseline)} files{Style.RESET_ALL}")

    try:
        while True:
            print(f"\n{Fore.YELLOW}Scan started at {datetime.now().strftime('%H:%M:%S')}...{Style.RESET_ALL}")

            current_baseline = {}
            current_files = set()

            for file_path in monitor_folder.rglob("*"):
                if file_path.is_file():
                    rel_path = str(file_path.relative_to(monitor_folder))
                    current_files.add(rel_path)
                    hash_val = calculate_sha256(file_path)
                    if hash_val:
                        current_baseline[rel_path] = hash_val

            # Compare
            deleted = set(old_baseline) - current_files
            new = current_files - set(old_baseline)
            modified = [f for f in current_files & set(old_baseline) if current_baseline[f] != old_baseline[f]]

            changes_found = bool(deleted or new or modified)

            if not changes_found:
                print(f"{Fore.GREEN}No changes — everything matches baseline.{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}!!! CHANGES DETECTED !!!{Style.RESET_ALL}")

                for f in deleted:
                    msg = f"[DELETED] {f}"
                    print(f"{Fore.RED}{msg}{Style.RESET_ALL}")
                    log_change(msg)

                for f in new:
                    msg = f"[NEW] {f}"
                    print(f"{Fore.YELLOW}{msg}{Style.RESET_ALL}")
                    log_change(msg)

                for f in modified:
                    msg = f"[MODIFIED] {f}"
                    print(f"{Fore.RED}{msg}{Style.RESET_ALL}")
                    log_change(msg)

                # Email on changes
                subject = "FIM ALERT: Changes Detected!"
                body = f"Changes in {monitor_folder}\n\n"
                if deleted: body += f"Deleted: {', '.join(deleted)}\n"
                if new: body += f"New: {', '.join(new)}\n"
                if modified: body += f"Modified: {', '.join(modified)}\n"
                body += f"\nTime: {datetime.now()}\nCheck baseline.json"
                send_email_alert(subject, body)

            # Update baseline
            save_baseline(current_baseline, baseline_path)

            print(f"{Fore.CYAN}Next scan in {interval_seconds} seconds...{Style.RESET_ALL}")
            time.sleep(interval_seconds)

    except KeyboardInterrupt:
        print(f"\n{Fore.CYAN}Stopped by user. Bye!{Style.RESET_ALL}")