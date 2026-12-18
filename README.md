# Telegram TDATA & Telethon Session Troubleshooting Checklist

> Engineering checklist for diagnosing `tdata` portable launch crashes, unexpected phone-number re-login prompts, Telethon / Pyrogram `.session + .json` parameter alignment, and proxy routing on Windows & Linux.

---

## 1. Why Portable Telegram `tdata` Crashes or Logs Out Immediately

When opening a `tdata` directory with Telegram Desktop Portable, 90% of instant logouts stem from one of six environment mismatches:

| # | Symptom | Root Cause | Fix |
|---|---|---|---|
| 1 | Opens login screen immediately | Folder nested twice (`tdata/tdata/D877F7...`) | Ensure `D877F783D5D3EF8C` & `key_datas` sit directly inside `tdata/` next to `Telegram.exe` |
| 2 | Crash on startup | Outdated `Telegram.exe` binary (< v5.x) | Always use the latest official `tportable-x64` release |
| 3 | Session terminated 10s after open | Shared/blacklisted datacenter proxy IP | Bind a dedicated clean SOCKS5 residential proxy matching the account's country code |
| 4 | Infinite "Connecting..." | System proxy vs Telegram internal proxy mismatch | Configure SOCKS5 directly inside Telegram or pass proxy via isolated container |
| 5 | Account frozen after opening 5+ folders | Launching multiple `tdata` copies concurrently from the same IP & machine fingerprint | Isolate each instance with unique proxy port + stagger launches |
| 6 | 2FA password rejected | Trailing whitespace or wrong encoding copied from text file | Strip whitespace cleanly or parse columns via a local parser |

---

## 2. Quick Python Sanity Check for `tdata` Folder Structure (`check_tdata.py`)

```python
from pathlib import Path
import sys

def check_tdata(folder: str) -> None:
    p = Path(folder)
    if not p.is_dir():
        print("FAIL: directory does not exist")
        sys.exit(1)
    entries = {x.name for x in p.iterdir()}
    has_key = "key_datas" in entries
    has_session_dir = any(len(n) == 16 and all(c in "0123456789ABCDEF" for c in n) for n in entries)
    if "tdata" in entries and not has_key:
        print("WARN: double-nested tdata/tdata detected! Move inner files up one level.")
        sys.exit(2)
    print(f"OK={has_key and has_session_dir} key_datas={has_key} session_hex_dir={has_session_dir}")

if __name__ == "__main__":
    check_tdata(sys.argv[1] if len(sys.argv) > 1 else "./tdata")
```

---

## 3. Session + JSON Alignment for Telethon / Pyrogram

When loading `.session` alongside its companion `.json` metadata file, always pass the exact `app_id`, `app_hash`, `device_model`, `system_version`, and `app_version` recorded in the JSON rather than falling back to Telethon defaults:

```python
import json
from telethon import TelegramClient

meta = json.load(open("account.json", "r", encoding="utf-8"))
client = TelegramClient(
    "account",
    meta["app_id"],
    meta["app_hash"],
    device_model=meta.get("device", "Desktop"),
    system_version=meta.get("sdk", "Windows 10"),
    app_version=meta.get("app_version", "5.6.3 x64"),
    lang_code=meta.get("lang_pack", "en"),
)
```

---

## 4. Helpful References & Free Browser-Local Utilities

- Bulk Account Text / 2FA Column Parser (100% Local, Zero Upload): https://goodhao.cc/en/tools/account-parser
- Pure Local 2FA TOTP Code Generator: https://goodhao.cc/en/tools/2fa
- Telegram TDATA & Physical SIM Technical Reference:
  - English: https://goodhao.cc/en/telegram-tdata-accounts | https://goodhao.cc/en/telegram-sim-accounts
  - 中文：https://goodhao.cc/telegram-sim-accounts | https://goodhao.cc/blog/gh-tg-05-tdata-crash-fix

## License

MIT License
