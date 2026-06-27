"""
Env Diff
=========
İki .env dosyası arasındaki farkları gösteren araç: hangi değişkenler
eklendi, hangileri silindi, hangilerinin değeri değişti. Farklı
ortamları (örn. .env.development vs .env.production) veya bir
geliştiricinin .env'ini örnek şablonla karşılaştırmak için kullanışlıdır.

Kullanım:
    python env_diff.py .env.development .env.production
    python env_diff.py .env .env.example --hide-values    # değerleri gösterme, sadece anahtar farkları
    python env_diff.py .env.old .env.new --json
"""

import argparse
import json
import re
import sys

KEY_VALUE_PATTERN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")


def parse_env_file(path: str) -> dict:
    """Bir .env dosyasını {anahtar: değer} sözlüğüne ayrıştırır.
    Yorumları (#) ve boş satırları atlar, tırnak işaretlerini temizler."""
    result = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                match = KEY_VALUE_PATTERN.match(line)
                if match:
                    key, value = match.group(1), match.group(2).strip()
                    if (value.startswith('"') and value.endswith('"')) or \
                       (value.startswith("'") and value.endswith("'")):
                        value = value[1:-1]
                    result[key] = value
    except FileNotFoundError:
        print(f"Hata: '{path}' bulunamadı.")
        sys.exit(1)
    return result


def diff_env_files(env_a: dict, env_b: dict) -> dict:
    keys_a = set(env_a.keys())
    keys_b = set(env_b.keys())

    only_in_a = sorted(keys_a - keys_b)
    only_in_b = sorted(keys_b - keys_a)
    common = keys_a & keys_b

    changed = sorted(k for k in common if env_a[k] != env_b[k])
    unchanged = sorted(k for k in common if env_a[k] == env_b[k])

    return {
        "only_in_a": only_in_a,
        "only_in_b": only_in_b,
        "changed": changed,
        "unchanged": unchanged,
    }


def mask_value(value: str, hide: bool) -> str:
    if not hide:
        return value
    if len(value) <= 4:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]


def print_report(diff: dict, env_a: dict, env_b: dict, file_a: str, file_b: str, hide_values: bool):
    print(f"📋 Env Diff: {file_a} ↔ {file_b}\n")

    if diff["only_in_a"]:
        print(f"🔵 Sadece {file_a}'da olan değişkenler ({len(diff['only_in_a'])}):")
        for key in diff["only_in_a"]:
            print(f"  - {key}={mask_value(env_a[key], hide_values)}")
        print()

    if diff["only_in_b"]:
        print(f"🟢 Sadece {file_b}'de olan değişkenler ({len(diff['only_in_b'])}):")
        for key in diff["only_in_b"]:
            print(f"  + {key}={mask_value(env_b[key], hide_values)}")
        print()

    if diff["changed"]:
        print(f"🟡 Değeri farklı olan değişkenler ({len(diff['changed'])}):")
        for key in diff["changed"]:
            val_a = mask_value(env_a[key], hide_values)
            val_b = mask_value(env_b[key], hide_values)
            print(f"  ~ {key}: {val_a} → {val_b}")
        print()

    print(f"✓ Aynı olan değişken sayısı: {len(diff['unchanged'])}")

    total_diffs = len(diff["only_in_a"]) + len(diff["only_in_b"]) + len(diff["changed"])
    if total_diffs == 0:
        print("\n✓ İki dosya tamamen aynı (anahtar ve değerler eşleşiyor).")


def main():
    parser = argparse.ArgumentParser(description="İki .env dosyası arasındaki farkları gösterir")
    parser.add_argument("file_a", help="Birinci .env dosyası")
    parser.add_argument("file_b", help="İkinci .env dosyası")
    parser.add_argument("--hide-values", action="store_true", help="Değerleri maskeleyerek göster (gizli bilgi koruması)")
    parser.add_argument("--json", action="store_true", help="JSON formatında çıktı")
    args = parser.parse_args()

    env_a = parse_env_file(args.file_a)
    env_b = parse_env_file(args.file_b)

    diff = diff_env_files(env_a, env_b)

    if args.json:
        output = {
            "file_a": args.file_a,
            "file_b": args.file_b,
            "only_in_a": diff["only_in_a"],
            "only_in_b": diff["only_in_b"],
            "changed": diff["changed"],
            "unchanged_count": len(diff["unchanged"]),
        }
        if not args.hide_values:
            output["values_a"] = {k: env_a[k] for k in diff["only_in_a"] + diff["changed"]}
            output["values_b"] = {k: env_b[k] for k in diff["only_in_b"] + diff["changed"]}
        print(json.dumps(output, indent=2, ensure_ascii=False))
    else:
        print_report(diff, env_a, env_b, args.file_a, args.file_b, args.hide_values)

    total_diffs = len(diff["only_in_a"]) + len(diff["only_in_b"]) + len(diff["changed"])
    sys.exit(1 if total_diffs > 0 else 0)


if __name__ == "__main__":
    main()
