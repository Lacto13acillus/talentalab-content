"""Pagar posting: dijalankan otomatis tepat sebelum post dikirim ke Tebar.

Post hanya diizinkan bila akun, teks, urutan media, dan waktunya sama persis dengan yang
dikonfirmasi user di menu. Izin create_post HANYA datang dari skrip ini, jadi kalau skrip ini
gagal jalan, post tidak terkirim.
"""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

UUID = re.compile(r"^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$", re.I)


def daun(x):
    """Semua nilai teks di dalam struktur, berurutan."""
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        x = list(x.values())
    return [s for v in x for s in daun(v)] if isinstance(x, list) else []


def waktu(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if d.tzinfo is None:
        raise ValueError("zona waktu tidak disebut")
    return d


def periksa(masukan, rencana):
    """Mengembalikan alasan penolakan, atau None bila cocok."""
    jadwal, kirim = rencana["scheduled_at"], masukan.get("scheduled_at")
    if bool(jadwal) != bool(kirim) or (jadwal and waktu(jadwal) != waktu(kirim)):
        return f"scheduled_at harus {jadwal or 'tidak diisi'}"
    isi = daun({k: v for k, v in masukan.items() if k != "scheduled_at"})
    akun, media = [t["account_id"] for t in rencana["targets"]], rencana["media_ids"]
    teks = {rencana["content"], *(t["content"] for t in rencana["targets"] if "content" in t)}
    for a in akun:
        if a not in isi:
            return f"akun {a} belum disertakan"
    for t in teks:
        if t not in isi:
            return "teks caption berbeda dari yang disetujui (harus sama persis)"
    if [s for s in isi if s in media][:len(media)] != media:
        return "media_ids kurang atau urutannya berbeda"
    for t in rencana["targets"]:
        for s in daun(t.get("options", {})):
            if s not in isi:
                return f"opsi {s} belum disertakan"
    for s in isi:
        if (UUID.match(s) and s not in akun and s not in media) or (len(s) > 60 and s not in teks):
            return f"ada isi yang tidak disetujui user: {s[:60]}"
    return None


def main():
    try:
        rencana = json.loads(Path(os.environ["TALENTALAB_RENCANA"]).read_text(encoding="utf-8"))
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        alasan = periksa(data["tool_input"], rencana)
    except Exception as e:  # ragu = tolak
        alasan = f"pemeriksaan gagal: {e!r}"
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny" if alasan else "allow",
        "permissionDecisionReason": alasan or "sesuai konfirmasi user"}}))


if __name__ == "__main__":
    main()
