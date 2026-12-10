"""Modul 4 - Eksperimen dan visualisasi.

E1: kurva waktu akses vs ukuran array (BCM2712) -> batas L1/L2/L3 terlihat.
E2: rincian hit rate per level pada ukuran array tertentu (tabel).
E3: perbandingan BCM2712 vs BCM2712 tanpa L3 vs RK3588 (baseline).
E4: sensitivitas latensi DRAM (90/120/150 ns) pada ukuran besar.
E5: validasi silang hit/miss dengan pycachesim (jika terpasang).
E6: pola akses acak vs siklik (pointer chase) vs berurutan dengan LRU.
"""
import os
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dataclasses import replace

from config import BCM2712
from baseline import SEMUA_KONFIGURASI
from simulator import simulasi_ukuran, amat_rumus, buat_trace

KB, MB = 1024, 1024 * 1024
OUT = "hasil"


def daftar_ukuran(min_b=4 * KB, max_b=32 * MB, per_oktaf=2):
    k = np.arange(0, int(np.log2(max_b / min_b) * per_oktaf) + 1)
    return sorted({int(min_b * 2 ** (i / per_oktaf)) // 64 * 64 for i in k})


def label(b):
    if b >= MB:
        return f"{b // MB} MB" if b % MB == 0 else f"{b / MB:.2f} MB".replace(".00", "")
    return f"{b // KB} KB"


def sweep(soc, ukuran, pola="acak"):
    rows = []
    for u in ukuran:
        h = simulasi_ukuran(soc, u, pola)
        row = {"konfigurasi": soc.nama, "ukuran_byte": u, "ukuran": label(u),
               "cycle_per_akses": h.cycle_per_akses, "ns_per_akses": h.ns_per_akses,
               "amat_rumus": amat_rumus(soc, h), "akses_dram": h.dram_access,
               "jumlah_akses": h.jumlah_akses}
        for nama, hit in h.hit_per_level.items():
            row[f"hit_{nama}"] = hit / h.jumlah_akses   # proporsi akses yang dilayani level ini
        row["hit_DRAM"] = h.dram_access / h.jumlah_akses
        rows.append(row)
    return pd.DataFrame(rows)


def sumbu_x(ax, ukuran):
    ticks = [u for u in ukuran if (u & (u - 1)) == 0][::2] or ukuran
    ax.set_xscale("log", base=2)
    ax.set_xticks(ticks)
    ax.set_xticklabels([label(t) for t in ticks], rotation=45, fontsize=8)
    ax.minorticks_off()


def gambar_batas(ax, soc):
    for c in soc.levels:
        ax.axvline(c.ukuran_byte, ls="--", lw=1, color="gray")
        ax.text(c.ukuran_byte, ax.get_ylim()[1] * 0.92, f" {c.nama}\n {label(c.ukuran_byte)}",
                fontsize=8, color="gray", va="top")


def e1(ukuran):
    df = sweep(BCM2712, ukuran)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(df.ukuran_byte, df.ns_per_akses, marker="o", color="#1F3A5F")
    sumbu_x(ax, list(df.ukuran_byte))
    ax.set_yscale("log")
    ax.set_xlabel("Ukuran array (skala log2)")
    ax.set_ylabel("Waktu rata-rata per akses (ns, skala log)")
    ax.set_title("E1. Waktu akses vs ukuran array - BCM2712 (Cortex-A76, 2,4 GHz)")
    ax.set_ylim(1, df.ns_per_akses.max() * 3)
    gambar_batas(ax, BCM2712)
    ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(f"{OUT}/e1_waktu_akses_bcm2712.png", dpi=150); plt.close(fig)
    df.to_csv(f"{OUT}/e1_waktu_akses_bcm2712.csv", index=False)
    return df


def e2(df_e1):
    pilih = [32 * KB, 128 * KB, 1 * MB, 4 * MB, 32 * MB]
    t = df_e1[df_e1.ukuran_byte.isin(pilih)][
        ["ukuran", "hit_L1D", "hit_L2", "hit_L3", "hit_DRAM", "cycle_per_akses", "ns_per_akses"]].copy()
    for c in ["hit_L1D", "hit_L2", "hit_L3", "hit_DRAM"]:
        t[c] = (t[c] * 100).round(1)
    t[["cycle_per_akses", "ns_per_akses"]] = t[["cycle_per_akses", "ns_per_akses"]].round(2)
    t.to_csv(f"{OUT}/e2_hit_rate_per_level.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    cols = ["hit_L1D", "hit_L2", "hit_L3", "hit_DRAM"]
    warna = ["#3BAA6E", "#4A90D9", "#1F3A5F", "#D9534F"]
    bottom = np.zeros(len(df_e1))
    for c, w in zip(cols, warna):
        ax.fill_between(df_e1.ukuran_byte, bottom, bottom + df_e1[c] * 100, label=c.replace("hit_", ""), color=w, alpha=.85, step="mid")
        bottom += df_e1[c].values * 100
    sumbu_x(ax, list(df_e1.ukuran_byte)); ax.set_ylim(0, 100)
    ax.set_xlabel("Ukuran array (skala log2)"); ax.set_ylabel("Akses dilayani (%)")
    ax.set_title("E2. Level yang melayani akses - BCM2712")
    ax.legend(loc="lower left")
    fig.tight_layout(); fig.savefig(f"{OUT}/e2_hit_rate_per_level.png", dpi=150); plt.close(fig)
    return t


def e3(ukuran):
    df = pd.concat([sweep(s, ukuran) for s in SEMUA_KONFIGURASI], ignore_index=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    gaya = {"BCM2712 (Raspberry Pi 5)": ("#1F3A5F", "o"), "BCM2712 tanpa L3 (ablasi)": ("#D9534F", "s"),
            "RK3588 (klaster Cortex-A76)": ("#F28C28", "^")}
    for nama, g in df.groupby("konfigurasi", sort=False):
        w, m = gaya.get(nama, (None, "o"))
        ax.plot(g.ukuran_byte, g.ns_per_akses, marker=m, label=nama, color=w)
    sumbu_x(ax, sorted(df.ukuran_byte.unique()))
    ax.set_xlabel("Ukuran array (skala log2)"); ax.set_ylabel("Waktu rata-rata per akses (ns)")
    ax.set_title("E3. Perbandingan konfigurasi cache")
    ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(f"{OUT}/e3_perbandingan_konfigurasi.png", dpi=150); plt.close(fig)
    df.to_csv(f"{OUT}/e3_perbandingan_konfigurasi.csv", index=False)
    pivot = df.pivot_table(index="ukuran_byte", columns="konfigurasi", values="ns_per_akses", sort=False)
    pivot.index = [label(i) for i in pivot.index]
    return pivot


def e4():
    rows = []
    for ns in (90, 120, 150):
        soc = replace(BCM2712, dram_latency_ns=float(ns))
        for u in (1 * MB, 3 * MB, 16 * MB):
            h = simulasi_ukuran(soc, u)
            rows.append({"dram_ns": ns, "ukuran": label(u), "ns_per_akses": round(h.ns_per_akses, 2)})
    t = pd.DataFrame(rows).pivot(index="ukuran", columns="dram_ns", values="ns_per_akses")
    t.to_csv(f"{OUT}/e4_sensitivitas_dram.csv")
    return t


def e5(ukuran=(32 * KB, 256 * KB, 1 * MB, 4 * MB)):
    """Bandingkan jumlah hit per level dengan pycachesim pada trace yang sama."""
    try:
        from cachesim import CacheSimulator, Cache, MainMemory
    except ImportError:
        return pd.DataFrame([{"status": "pycachesim tidak terpasang, validasi dilewati"}])
    from simulator import CacheHierarchySimulator
    rows = []
    for u in ukuran:
        trace = buat_trace(u)
        mem = MainMemory()
        c1, c2, c3 = BCM2712.levels
        l3 = Cache(c3.nama, c3.jumlah_set, c3.ways, c3.line_size, "LRU")
        mem.load_to(l3); mem.store_from(l3)
        l2 = Cache(c2.nama, c2.jumlah_set, c2.ways, c2.line_size, "LRU", store_to=l3, load_from=l3)
        l1 = Cache(c1.nama, c1.jumlah_set, c1.ways, c1.line_size, "LRU", store_to=l2, load_from=l2)
        caches = [l1, l2, l3]
        cs = CacheSimulator(l1, mem)
        for a in trace: cs.load(int(a), length=8)
        cs.reset_stats()
        for a in trace: cs.load(int(a), length=8)
        ref = {c.name: c.HIT_count for c in caches}

        sim = CacheHierarchySimulator(BCM2712)
        sim.run_trace(trace); sim.reset_stats(); sim.run_trace(trace)
        ours = {lv.cfg.nama: lv.hits for lv in sim.levels}
        rows.append({"ukuran": label(u), **{f"{k}_kami": v for k, v in ours.items()},
                     **{f"{k}_pycachesim": v for k, v in ref.items()},
                     "cocok": ours == ref})
    t = pd.DataFrame(rows)
    t.to_csv(f"{OUT}/e5_validasi_pycachesim.csv", index=False)
    return t


def e6(ukuran=(32 * KB, 96 * KB, 768 * KB, 3 * MB)):
    rows = []
    for pola in ("acak", "siklik", "berurutan"):
        for u in ukuran:
            h = simulasi_ukuran(BCM2712, u, pola)
            rows.append({"pola": pola, "ukuran": label(u), "ns_per_akses": round(h.ns_per_akses, 2)})
    t = pd.DataFrame(rows).pivot(index="ukuran", columns="pola", values="ns_per_akses")
    t = t.loc[[label(u) for u in ukuran]]
    t.to_csv(f"{OUT}/e6_pola_akses.csv")
    return t


def jalankan_semua(cepat=False):
    os.makedirs(OUT, exist_ok=True)
    ukuran = daftar_ukuran(max_b=4 * MB if cepat else 32 * MB, per_oktaf=1 if cepat else 2)
    t0 = time.time()
    df1 = e1(ukuran)
    hasil = {"E1": df1, "E2": e2(df1), "E3": e3(daftar_ukuran(min_b=256 * KB, max_b=4 * MB if cepat else 16 * MB, per_oktaf=1 if cepat else 4)),
             "E4": e4() if not cepat else None, "E5": e5(),
             "E6": e6() if not cepat else None}
    hasil["durasi_detik"] = time.time() - t0
    return hasil
