import random, math, statistics

# ---------- population ----------
def sample_size():
    size = 0.1 * random.paretovariate(1.7)
    while size > 12:
        size = 0.1 * random.paretovariate(1.7)   # reroll once size is greater
    return size

def make_target():
    size = sample_size()
    mass = 32.92 * size**2.5 * random.uniform(0.3, 3)   # b=2.5, k anchored to Envisat, scatter
    return {
        "size": size,
        "mass": mass,
        "altitude": round(random.uniform(160, 2001), 2),
        "tumble": round(random.uniform(0, 31), 2),
        "inclination": round(random.uniform(0, 100), 2),
    }

def make_large_target():
    size = random.uniform(1, 10)          # metres — derelict range, Envisat ~9 m
    mass = 32.92 * size**2.5 * random.uniform(0.3, 3)
    return {
        "size": size,
        "mass": mass,
        "altitude": round(random.uniform(160, 2001), 2),
        "inclination": round(random.uniform(0, 100), 2),
        "tumble": round(random.uniform(0, 31), 2),
    }

# ---------- capture models ----------
def score_laser(size):
    score = (size - 0.20) / -0.18
    if score < 0:
        return 0.0
    elif score > 1:
        return 1.0
    return score

def score_net(size, tumble):
    if size < 0.5:
        return 0.0            # too small for the net to engage
    elif size > 3.0:
        return 0.0            # exceeds net capacity — bursts
    else:
        size_score = (size - 0.5) / 2.5   # rising band, 0 -> 1

    if tumble > 8:            # : placeholder cutof
        return 0.0            # spinning too fast, net can't close safely

    return size_score

def score_ion(size, mass):
    size_raw = (size - 2) / (5 - 2)   # TODO: source the 2 m and 5 m endpoints
    size_score = max(0.0, min(1.0, size_raw))
    rising  = max(0.0, min(1.0, (mass - 300) / 1700))
    falling = max(0.0, min(1.0, (mass - 8000) / -6000))
    mass_score = min(rising, falling)
    return min(size_score, mass_score)

# ---------- orbital mechanics ----------
GM = 3.986e14
RE = 6371000
V_E = 3000          # m/s exhaust velocity,
M_LAUNCH = 1000     # kg delivered to orbit, 
DRY_MASS = {"laser": 200, "net": 200, "ion": 200, "detox": 500}

def mission_budget(architecture):
    return V_E * math.log(M_LAUNCH / DRY_MASS[architecture])

def orbital_velocity(alt_km):
    r = RE + alt_km * 1000
    return math.sqrt(GM / r)

def hop_dv(alt_a, inc_a, alt_b, inc_b):
    v_a = orbital_velocity(alt_a)
    v_b = orbital_velocity(alt_b)
    dv_alt = abs(v_b - v_a)
    d_inc = math.radians(abs(inc_b - inc_a))
    dv_plane = 2 * v_b * math.sin(d_inc / 2)
    return dv_alt + dv_plane

def capture_score(architecture, nxt):
    laser_s = score_laser(nxt["size"])
    net_s   = score_net(nxt["size"], nxt["tumble"])
    ion_s   = score_ion(nxt["size"], nxt["mass"])

    if architecture == "laser":
        return laser_s
    elif architecture == "net":
        return net_s
    elif architecture == "ion":
        return ion_s
    elif architecture == "detox":
        return max(laser_s, net_s, ion_s)

def value_per_fuel(c, current, architecture):
    best_s = capture_score(architecture, c)
    fuel = hop_dv(current["altitude"], current["inclination"],
                  c["altitude"], c["inclination"])
    return best_s / (fuel + 1)

# ---------- mission model ----------
# CHANGE 1: density and part are now arguments instead of hardcoded
def run_mission(architecture, catalog, density=0.30, part="B"):
    if part == "B":
        budget = mission_budget(architecture)   # dry mass determines reach
    else:
        budget = 3000                           # Part A: same budget for everyone

    spent = 0
    mass_removed = 0
    targets_removed = 0
    current = make_target()

    for i in range(500):
        candidates = []
        for _ in range(10):
            if random.random() < density:       # CHANGE 2: was hardcoded 0.30
                candidates.append(random.choice(catalog))
            else:
                candidates.append(make_target())

        affordable = [c for c in candidates
                      if spent + hop_dv(current["altitude"], current["inclination"],
                                        c["altitude"], c["inclination"]) <= budget]
        if not affordable:
            break

        nxt = max(affordable, key=lambda c: value_per_fuel(c, current, architecture))

        hop = hop_dv(current["altitude"], current["inclination"],
                     nxt["altitude"], nxt["inclination"])
        if spent + hop > budget:
            break

        spent = spent + hop
        current = nxt

        if random.random() < capture_score(architecture, nxt):
            mass_removed = mass_removed + nxt["mass"]
            targets_removed = targets_removed + 1

    return mass_removed, targets_removed

# ---------- CHANGE 3: sweep both parts and all three densities ----------
n_catalogs = 30
n_missions = 500
ARCHS = ["laser", "net", "ion", "detox"]

for part in ["A", "B"]:
    for density in [0.05, 0.30, 0.60]:
        results = {a: {"mass": [], "objects": []} for a in ARCHS}   # reset per cell

        for c in range(n_catalogs):
            catalog = [make_large_target() for _ in range(40)]      # fresh catalog each time

            for architecture in ARCHS:
                total_mass = 0
                total_targets = 0
                for m in range(n_missions):
                    mass, targets = run_mission(architecture, catalog, density, part)
                    total_mass += mass
                    total_targets += targets

                results[architecture]["mass"].append(total_mass / n_missions)
                results[architecture]["objects"].append(total_targets / n_missions)

        print(f"=== PART {part} | catalog fraction {density} | {n_catalogs} catalogs ===")
        for architecture in ARCHS:
            mass_mean  = statistics.mean(results[architecture]["mass"])
            mass_sd    = statistics.stdev(results[architecture]["mass"])
            obj_mean   = statistics.mean(results[architecture]["objects"])
            obj_sd     = statistics.stdev(results[architecture]["objects"])
            print(f"  {architecture:<6} mass {mass_mean:9.1f} +/- {mass_sd:7.1f}"
                  f"   objects {obj_mean:5.2f} +/- {obj_sd:4.2f}")
        print()

