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
