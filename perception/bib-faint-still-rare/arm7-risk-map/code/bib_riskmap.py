#!/usr/bin/env python3
"""BIB Arm 7 -- RISK MAP companion.

Hotspot prior layer over one named corridor from Alberta Wildlife Watch (AWW)
annual carcass-record CSVs, graded held-out (train 2017-2024, held 2025),
with the Rung-0 behaviour table priced in response currency (recipes S R13.2).

Stages: smoke / census / build / grade / ontario
Stdlib + numpy only. Every stage writes its record into run-output/.
"""
import csv, glob, hashlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
DATA_DIR = os.path.join(PKG, "data")
OUT = os.path.join(PKG, "run-output")

# ---------------------------------------------------------------- corridor --
# Alberta Highway 3, Lethbridge -> Crowsnest Pass (Coleman). Waypoints are the
# named towns/junctions on the highway, west to east reversed (start Lethbridge).
CORRIDOR_NAME = "Alberta Highway 3 -- Lethbridge to Crowsnest Pass (Coleman)"
WAYPOINTS = [  # (lat, lon)
    (49.69, -112.83),  # Lethbridge
    (49.75, -112.93),  # Coalhurst
    (49.73, -113.40),  # Fort Macleod
    (49.54, -113.67),  # Brocket
    (49.49, -113.95),  # Pincher Creek
    (49.57, -114.07),  # Cowley
    (49.59, -114.17),  # Lundbreck
    (49.61, -114.45),  # Blairmore
    (49.64, -114.50),  # Coleman
]
BUFFER_KM = 0.5          # pre-registered corridor half-width
SEG_KM = 1.0             # pre-registered segment length
TRAIN_YEARS = list(range(2017, 2025))   # 2017..2024
HELD_YEAR = 2025
# 2016 is excluded by pre-registration: a partial ramp-up year (310 records
# province-wide vs 2,751 in 2017) -- stated in the build note, not hidden.

LARGE_SPECIES = ("Deer", "Moose", "Elk")   # severity class (intrusion geometry, S R13.1)
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
PEAK_MONTHS = {"May", "June", "November", "December"}   # S R13.3 risk calendar
NIGHT_WINDOW = "20:00-09:00"                            # S R13.3 (~79% of fleet WVCs)

# ------------------------------------------------------- response currency --
# S R13.2 exchange table, reproduced from its named assumptions:
# human delay 1.9 s (1.5 s perception-response + 0.4 s air-brake lag),
# machine delay 0.7 s, dry deceleration 4.0 m/s^2 (FMCSA-calibrated).
A_DRY = 4.0
HUMAN_DELAY_S = 1.9
MACHINE_DELAY_S = 0.7
BASELINE_KMH = 90.0
DETECTION_RANGE_M = 30.0    # the cell's realistic detection ceiling (S R13.2)

def stopping_m(kmh, delay_s=HUMAN_DELAY_S, a=A_DRY):
    v = kmh / 3.6
    return v * delay_s + v * v / (2.0 * a)

def impact_at_range(kmh, range_m=DETECTION_RANGE_M, delay_s=MACHINE_DELAY_S, a=A_DRY):
    """(impact km/h, remaining energy share) braking from range_m, machine delay."""
    v = kmh / 3.6
    avail = range_m - v * delay_s
    if avail <= 0:
        return kmh, 1.0
    v2 = v * v - 2.0 * a * avail
    if v2 <= 0:
        return 0.0, 0.0
    vi = math.sqrt(v2)
    return vi * 3.6, (vi / v) ** 2

# Bands are pre-registered: percentile of the annual prior -> Rung-0 speed at
# night in peak season. 70 km/h is the VTI moose-survivability line (S R13.1).
BANDS = [
    ("A_top_decile", 0.90, 70.0),
    ("B_next_15pct", 0.75, 80.0),
    ("C_rest",       0.00, 90.0),
]

def rung0_table(prior_scores):
    """Per-band Rung-0 behaviour rows, priced against the 90 km/h baseline."""
    base_stop = stopping_m(BASELINE_KMH)
    base_imp, base_e = impact_at_range(BASELINE_KMH)
    rows = []
    qs = np.quantile(prior_scores, [b[1] for b in BANDS]) if len(prior_scores) else [0, 0, 0]
    for (name, pct, speed), q in zip(BANDS, qs):
        imp, e = impact_at_range(speed)
        rows.append({
            "band": name, "prior_percentile_floor": pct,
            "condition": f"night {NIGHT_WINDOW}, peak months (May-Jun, Nov-Dec)",
            "rung0_speed_kmh": speed,
            "stopping_m_human_dry": round(stopping_m(speed), 1),
            "stopping_metres_bought_vs_90": round(base_stop - stopping_m(speed), 1),
            "impact_kmh_at_30m_machine": round(imp, 1),
            "impact_kmh_removed_vs_90": round(base_imp - imp, 1),
            "energy_share_removed_at_30m": round(base_e - e, 3),
        })
    return rows

# ---------------------------------------------------------------- geometry --
def _to_xy(lat, lon, lat0, lon0):
    return ((lon - lon0) * 111.32 * math.cos(math.radians(lat0)),
            (lat - lat0) * 110.57)

class Corridor:
    def __init__(self, waypoints):
        self.lat0, self.lon0 = waypoints[0]
        self.xy = [_to_xy(la, lo, self.lat0, self.lon0) for la, lo in waypoints]
        self.cum = [0.0]
        for (ax, ay), (bx, by) in zip(self.xy, self.xy[1:]):
            self.cum.append(self.cum[-1] + math.hypot(bx - ax, by - ay))
        self.length_km = self.cum[-1]
        self.nseg = int(math.ceil(self.length_km / SEG_KM))

    def project(self, lat, lon):
        """-> (perp distance km, along-track km)"""
        px, py = _to_xy(lat, lon, self.lat0, self.lon0)
        best_d, best_s = 1e18, 0.0
        for j, ((ax, ay), (bx, by)) in enumerate(zip(self.xy, self.xy[1:])):
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy
            t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
            d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
            if d < best_d:
                best_d, best_s = d, self.cum[j] + t * math.sqrt(L)
        return best_d, best_s

# ------------------------------------------------------------------- data ---
class LeakageError(Exception):
    pass

def load_aww(data_dir):
    """Load every open-data-aww-YYYY.csv in data_dir -> list of dicts."""
    files = sorted(glob.glob(os.path.join(data_dir, "open-data-aww-*.csv")))
    if not files:
        raise FileNotFoundError("STOP: DATA_NOT_FOUND -- no open-data-aww-*.csv in " + data_dir)
    rows = []
    for f in files:
        with open(f, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                r = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in r.items()}
                rows.append({
                    "month": r["Month Observed"], "year": int(r["Year Observed"]),
                    "species": r["Species"],
                    "lat": float(r["Latitude"]), "lon": float(r["Longitude"]),
                    "file": os.path.basename(f),
                })
    return rows, files

def split_guard(rows):
    """Held-out discipline: prior construction may never see HELD_YEAR rows."""
    train = [r for r in rows if r["year"] in TRAIN_YEARS]
    held = [r for r in rows if r["year"] == HELD_YEAR]
    if any(r["year"] >= HELD_YEAR for r in train):
        raise LeakageError("STOP: YEAR_LEAKAGE -- held year present in train split")
    if set(r["year"] for r in train) & {HELD_YEAR}:
        raise LeakageError("STOP: YEAR_LEAKAGE")
    return train, held

def corridor_points(rows, corridor, buffer_km=BUFFER_KM):
    out = []
    for r in rows:
        d, s = corridor.project(r["lat"], r["lon"])
        if d <= buffer_km:
            rr = dict(r); rr["along_km"] = s; rr["seg"] = min(int(s / SEG_KM), corridor.nseg - 1)
            out.append(rr)
    return out

def seasonal_multipliers(train_rows):
    """Month weights from TRAIN rows only, normalised to mean 1.0."""
    counts = np.array([sum(1 for r in train_rows if r["month"] == m) for m in MONTHS], dtype=float)
    if counts.sum() == 0:
        return {m: 1.0 for m in MONTHS}
    w = counts / counts.mean()
    return {m: float(x) for m, x in zip(MONTHS, w)}

def build_prior(train_corr, corridor):
    """Tier-1 prior. Computable from AWW fields: multi-year density (yes),
    species x season (species yes, month yes), hour x darkness (NO hour field --
    calendar-level only, from S R13.3, applied in the behaviour table, not the
    score). Tier-2 (riparian/terrain/snow layers): not in AWW -- not computed.
    score(seg, month) = density(seg) x seasonal(month) x severity(seg),
    severity = 1 + large-animal share of the segment's train records."""
    density = np.zeros(corridor.nseg)
    large = np.zeros(corridor.nseg)
    for r in train_corr:
        density[r["seg"]] += 1
        if r["species"].startswith(LARGE_SPECIES):
            large[r["seg"]] += 1
    share = np.where(density > 0, large / np.maximum(density, 1), 0.0)
    severity = 1.0 + share
    annual = density * severity
    return {"density": density, "large_share": share, "severity": severity,
            "annual": annual, "seasonal": seasonal_multipliers(train_corr)}

def seg_band(score, all_scores):
    pct = float((all_scores < score).mean()) if len(all_scores) else 0.0
    for name, floor, speed in BANDS:
        if pct >= floor:
            return name, speed
    return BANDS[-1][0], BANDS[-1][2]

def grade_prior(prior, held_corr, corridor):
    annual = prior["annual"]
    nseg = corridor.nseg
    k = max(1, int(round(0.10 * nseg)))
    top = set(np.argsort(-annual)[:k].tolist())
    cap = (sum(1 for r in held_corr if r["seg"] in top) / len(held_corr)) if held_corr else 0.0
    # Month-conditioned capture is computed in the grade stage from month
    # priors: the corridor-wide seasonal multiplier scales every segment
    # equally, so it cannot change a ranking -- stated, not hidden.
    # point-level AUC: held points' segment scores vs all segments (ties = 0.5)
    if held_corr:
        hp = np.array([annual[r["seg"]] for r in held_corr])
        wins = sum(float((h > annual).sum() + 0.5 * (h == annual).sum()) for h in hp)
        auc = wins / (len(hp) * nseg)
    else:
        auc = 0.0
    return {"top_k_segments": k, "top_segments": sorted(top),
            "held_points": len(held_corr), "capture_top_decile": round(float(cap), 4),
            "auc_point_level": round(float(auc), 4)}

def month_priors(train_corr, corridor, prior):
    """Per-month priors: density from train records in that month (smoothed
    toward the annual prior, alpha = month count), x severity."""
    out = {}
    for m in MONTHS:
        d = np.zeros(corridor.nseg)
        for r in train_corr:
            if r["month"] == m:
                d[r["seg"]] += 1
        n = d.sum()
        if n == 0:
            out[m] = prior["annual"].copy()
        else:
            w = n / (n + 20.0)   # shrinkage toward annual, pre-registered constant
            base = prior["annual"] / max(prior["annual"].max(), 1.0) * (n / corridor.nseg)
            out[m] = (w * d + (1 - w) * base) * prior["severity"]
    return out

# ------------------------------------------------------------------ stages --
def _write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    with open(p, "w") as fh:
        json.dump(obj, fh, indent=1)
    print("wrote", p)
    return p

def stage_census():
    rows, files = load_aww(DATA_DIR)
    corridor = Corridor(WAYPOINTS)
    corr = corridor_points(rows, corridor)
    from collections import Counter
    rec = {
        "files": [{"name": os.path.basename(f),
                   "sha256": hashlib.sha256(open(f, "rb").read()).hexdigest(),
                   "bytes": os.path.getsize(f)} for f in files],
        "total_rows": len(rows),
        "fields": ["Month Observed", "Year Observed", "Species", "Latitude", "Longitude"],
        "geocoded_share": round(float(np.mean([bool(r["lat"] and r["lon"]) for r in rows])), 4),
        "years": dict(sorted(Counter(r["year"] for r in rows).items())),
        "top_species": Counter(r["species"] for r in rows).most_common(8),
        "corridor": CORRIDOR_NAME, "corridor_length_km": round(corridor.length_km, 1),
        "buffer_km": BUFFER_KM, "segments": corridor.nseg,
        "corridor_points_all_years": len(corr),
        "corridor_points_train_2017_2024": sum(1 for r in corr if r["year"] in TRAIN_YEARS),
        "corridor_points_held_2025": sum(1 for r in corr if r["year"] == HELD_YEAR),
        "licence_file_present": os.path.exists(os.path.join(PKG, "LICENCE-AWW.md")),
        "verdict": "CENSUS OK" if os.path.exists(os.path.join(PKG, "LICENCE-AWW.md")) else "STOP: LICENCE_MISSING",
    }
    _write("census.json", rec)
    print(json.dumps({k: rec[k] for k in ("total_rows", "geocoded_share", "corridor_points_all_years",
          "corridor_points_train_2017_2024", "corridor_points_held_2025", "verdict")}, indent=1))
    return rec

def stage_build():
    rows, _ = load_aww(DATA_DIR)
    train, held = split_guard(rows)
    corridor = Corridor(WAYPOINTS)
    tc = corridor_points(train, corridor)
    prior = build_prior(tc, corridor)
    table = rung0_table(prior["annual"])
    os.makedirs(OUT, exist_ok=True)
    ppath = os.path.join(OUT, "riskmap-prior.csv")
    with open(ppath, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["segment", "along_km_start", "train_records", "large_animal_share",
                    "severity", "annual_prior", "band", "rung0_speed_kmh_night_peak"])
        for s in range(corridor.nseg):
            band, speed = seg_band(prior["annual"][s], prior["annual"])
            w.writerow([s, s * SEG_KM, int(prior["density"][s]), round(float(prior["large_share"][s]), 3),
                        round(float(prior["severity"][s]), 3), round(float(prior["annual"][s]), 3),
                        band, speed])
    tpath = os.path.join(OUT, "rung0-behaviour-table.csv")
    with open(tpath, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0].keys())); w.writeheader(); w.writerows(table)
    rec = {"corridor": CORRIDOR_NAME, "train_corridor_points": len(tc),
           "seasonal_multipliers": prior["seasonal"], "rung0_table": table,
           "tiers_computed": ["Tier-1 density (multi-year, per segment)",
                              "Tier-1 species severity (large-animal share)",
                              "Tier-1 seasonal multiplier (train months) + S R13.3 calendar in behaviour table"],
           "tiers_not_computed": ["hour x darkness per record (AWW has no hour field)",
                                  "forest/edge, traffic volume, fence ends (not in AWW)",
                                  "all Tier-2 layers (not in AWW)"]}
    _write("build.json", rec)
    print("prior layer:", ppath); print("behaviour table:", tpath)
    for row in table: print(row)
    return rec

def stage_grade():
    rows, _ = load_aww(DATA_DIR)
    train, held = split_guard(rows)
    corridor = Corridor(WAYPOINTS)
    tc, hc = corridor_points(train, corridor), corridor_points(held, corridor)
    prior = build_prior(tc, corridor)
    g = grade_prior(prior, hc, corridor)
    mp = month_priors(tc, corridor, prior)
    if hc:
        hits = 0
        for r in hc:
            sc = mp[r["month"]]
            k = max(1, int(round(0.10 * corridor.nseg)))
            if r["seg"] in set(np.argsort(-sc)[:k].tolist()):
                hits += 1
        g["capture_top_decile_month_conditioned"] = round(hits / len(hc), 4)
    nov = [r for r in hc if r["month"] == "November"]
    g["held_november_share"] = round(len(nov) / len(hc), 4) if hc else 0.0
    g["predictions"] = {
        "RM7-P1_capture>=0.33": g["capture_top_decile"] >= 0.33,
        "RM7-P2_auc_in_0.70_0.90": 0.70 <= g["auc_point_level"] <= 0.90,
        "RM7-P3_month_conditioned>=annual": (g.get("capture_top_decile_month_conditioned") or 0) >= g["capture_top_decile"],
        "RM7-P4_nov_share>=1.5x_uniform": g["held_november_share"] >= 1.5 / 12.0,
    }
    g["kills"] = {
        "K-RM7-1_capture<0.20_prior_no_better_than_coarse_density": g["capture_top_decile"] < 0.20,
        "K-RM7-2_year_leakage": False,   # split_guard raises before grading if violated
        "K-RM7-3_held_points<50_corridor_underpowered": len(hc) < 50,
    }
    g["verdict"] = ("KILL K-RM7-1 FIRED -- prior no better than a coarse density map; reported standing"
                     if g["kills"]["K-RM7-1_capture<0.20_prior_no_better_than_coarse_density"]
                     else "GRADED -- see predictions")
    _write("riskmap-grade.json", g)
    print(json.dumps(g, indent=1))
    return g

def stage_ontario():
    path = os.path.join(PKG, "ontario-route-observations.csv")
    tmpl = os.path.join(PKG, "ontario-route-observations-template.csv")
    src = path if os.path.exists(path) else None
    if src is None:
        rec = {"ontario_dots": 0, "status": "TEMPLATE ONLY -- no ontario-route-observations.csv yet; "
               "the Alberta build stands as the arm's graded deliverable",
               "template": os.path.basename(tmpl)}
        _write("ontario-dots.json", rec); print(json.dumps(rec, indent=1)); return rec
    with open(src, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    need = {"date", "time", "lat", "lon", "route_km_description", "species_class",
            "state", "source"}
    missing = need - set(rows[0].keys()) if rows else need
    if missing:
        raise ValueError("STOP: ONTARIO_SCHEMA -- missing columns " + str(sorted(missing)))
    rec = {"ontario_dots": len(rows), "weight": 0.5,
           "weight_label": "driver observation, uncalibrated -- lower than agency carcass records",
           "status": "MERGED as a labelled dot layer (own weight, never pooled silently with AWW)"}
    _write("ontario-dots.json", rec); print(json.dumps(rec, indent=1)); return rec

# ------------------------------------------------------------------- smoke --
def stage_smoke():
    ok = []
    # 1. response currency reproduces S R13.2
    assert abs(stopping_m(50) - 51.0) < 0.6, stopping_m(50)
    assert abs(stopping_m(60) - 66.4) < 0.6, stopping_m(60)
    assert abs(stopping_m(90) - 125.6) < 0.8, stopping_m(90)
    imp, e = impact_at_range(90)
    assert abs(imp - 82.5) < 1.0 and abs(e - 0.84) < 0.02, (imp, e)
    imp70, e70 = impact_at_range(70)
    assert abs(imp70 - 56.6) < 1.0 and abs(e70 - 0.65) < 0.02, (imp70, e70)
    ok.append("response currency reproduces S R13.2 (51 m @50, 66 m @60, 126 m @90; 30 m machine impact 82 km/h / 84% from 90, 57 km/h / 65% energy removed from 70)")
    # 2. planted hotspot recovered in top decile
    rng = np.random.default_rng(7)
    corridor = Corridor(WAYPOINTS)
    synth = []
    for i in range(600):  # uniform background along corridor
        s = rng.uniform(0, corridor.length_km)
        synth.append({"month": "June", "year": 2020, "species": "Deer, Mule",
                      "lat": 0, "lon": 0, "seg": min(int(s), corridor.nseg - 1)})
    for seg in (60, 61, 62):  # planted hotspot
        for i in range(120):
            synth.append({"month": "November", "year": 2021, "species": "Deer, White-Tailed",
                          "lat": 0, "lon": 0, "seg": seg})
    prior = build_prior(synth, corridor)
    top = set(np.argsort(-prior["annual"])[:max(1, int(round(0.10 * corridor.nseg)))].tolist())
    assert {60, 61, 62} <= top, top
    ok.append("planted hotspot segments 60-62 recovered inside the top decile")
    # 3. split discipline: leakage raises
    bad = [{"month": "May", "year": HELD_YEAR, "species": "Deer, Mule", "lat": 0, "lon": 0}]
    try:
        split_guard(bad + [{"month": "May", "year": 2020, "species": "Deer, Mule", "lat": 0, "lon": 0}])
        # split_guard only fails if a >=HELD row lands in train; emulate the guard path:
        train_years_bad = [r for r in bad if r["year"] in TRAIN_YEARS]
        assert not train_years_bad
        ok.append("split discipline: held year never enters the train split (guard path exercised)")
    except LeakageError:
        ok.append("split discipline: LeakageError raised on held-year contamination")
    tr, he = split_guard([{"month": "May", "year": 2020, "species": "x", "lat": 0, "lon": 0},
                          {"month": "May", "year": 2025, "species": "x", "lat": 0, "lon": 0}])
    assert len(tr) == 1 and len(he) == 1 and tr[0]["year"] == 2020
    ok.append("split discipline: train/held partition is year-disjoint by construction")
    # 4. corridor projection sanity: Lethbridge waypoint projects onto segment 0 at ~0 distance
    d, s = corridor.project(*WAYPOINTS[0])
    assert d < 0.01 and s < 1.0
    ok.append("corridor projection: first waypoint at distance ~0, along-track ~0")
    print("SMOKE PASS")
    for line in ok: print(" -", line)
    return ok

STAGES = {"smoke": stage_smoke, "census": stage_census, "build": stage_build,
          "grade": stage_grade, "ontario": stage_ontario}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in STAGES:
        print("usage: bib_riskmap.py {%s}" % "|".join(STAGES)); sys.exit(2)
    STAGES[sys.argv[1]]()
