"""
DHAROHAR: Legacy of Bharat — Game Simulation
=============================================
Simulates random and heuristic players to measure:
  1. Average game length (rounds)
  2. Win rate by seat position
  3. Win rate by strategy
  4. Average scores and score distributions
  5. Monument claim rates

Usage:  python dharohar_simulation.py
"""

import random
from collections import defaultdict, Counter
from itertools import permutations

# ─── CONSTANTS ────────────────────────────────────────────────────────────────

NUM_SIMS        = 10_000
TOTAL_SPACES    = 40
SPACES_PER_REG  = 10
HAND_LIMIT      = 8
REGIONS         = ["North", "East", "South", "West"]
GOOD_TYPES      = ["Gems", "Spices", "Silk", "Cotton"]
REGION_GOOD     = {"North": "Gems", "East": "Silk", "South": "Spices", "West": "Cotton"}

# Space layout per region (local positions 0-9)
#   0=Mon, 1=Bazaar, 2=Mon, 3=Heritage, 4=Mon, 5=Bazaar, 6=Mon, 7=Heritage, 8=Mon, 9=Festival
SPACE_TYPES = ["Monument","Bazaar","Monument","Heritage","Monument",
               "Bazaar","Monument","Heritage","Monument","Festival"]

# Monument data: (name, tier, cost_dict, era)
MONUMENTS = {
    "North": [
        ("Sanchi Stupa",       1, {"Gems":2},                                       "Ancient"),
        ("Khajuraho Temples",  1, {"Gems":2},                                       "Medieval"),
        ("Hawa Mahal",         2, {"Gems":2, "Cotton":1},                           "Medieval"),
        ("Qutub Minar",        2, {"Gems":1, "Spices":1, "Silk":1},                "Medieval"),
        ("Taj Mahal",          3, {"Gems":1, "Spices":1, "Silk":1, "Cotton":1},    "Medieval"),
    ],
    "East": [
        ("Nalanda University", 1, {"Silk":2},                                       "Ancient"),
        ("Jagannath Temple",   1, {"Silk":2},                                       "Medieval"),
        ("Konark Sun Temple",  2, {"Silk":2, "Spices":1},                           "Medieval"),
        ("Victoria Memorial",  2, {"Gems":1, "Silk":1, "Cotton":1},                "Modern"),
        ("Kamakhya Temple",    3, {"Gems":1, "Spices":1, "Silk":1, "Cotton":1},    "Medieval"),
    ],
    "South": [
        ("Mahabalipuram",      1, {"Spices":2},                                     "Ancient"),
        ("Mysore Palace",      1, {"Spices":2},                                     "Modern"),
        ("Brihadeeswara",      2, {"Spices":2, "Gems":1},                           "Medieval"),
        ("Hampi Vittala",      2, {"Spices":1, "Silk":1, "Cotton":1},               "Medieval"),
        ("Meenakshi Temple",   3, {"Gems":1, "Spices":1, "Silk":1, "Cotton":1},    "Medieval"),
    ],
    "West": [
        ("Dholavira",          1, {"Cotton":2},                                     "Ancient"),
        ("Ajanta Caves",       1, {"Cotton":2},                                     "Ancient"),
        ("Ellora Caves",       2, {"Cotton":2, "Gems":1},                           "Medieval"),
        ("Rani ki Vav",        2, {"Spices":1, "Silk":1, "Cotton":1},               "Medieval"),
        ("Gateway of India",   3, {"Gems":1, "Spices":1, "Silk":1, "Cotton":1},    "Modern"),
    ],
}

# Artifact cards: 4 types x 4 regions = 16
ARTIFACT_TYPES = ["Textiles", "Sculptures", "Manuscripts", "Instruments"]

# Action die faces:  Build x2, Trade x2, Heritage x1, Festival x1
ACTION_FACES = ["Build","Build","Trade","Trade","Heritage","Festival"]

# Strategies
STRATEGIES = ["monument_focus", "balanced", "artifact_focus"]

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def space_info(pos):
    """Return (region, space_type, monument_index_or_None)."""
    ri   = pos // SPACES_PER_REG
    loc  = pos % SPACES_PER_REG
    region = REGIONS[ri]
    stype  = SPACE_TYPES[loc]
    mi = loc // 2 if stype == "Monument" else None
    return region, stype, mi


# ─── PLAYER ───────────────────────────────────────────────────────────────────

class Player:
    def __init__(self, pid, strategy, starting_goods):
        self.pid      = pid
        self.strategy = strategy
        self.position = 0
        self.goods    = defaultdict(int)
        for i in range(starting_goods):
            self.goods[GOOD_TYPES[i % 4]] += 1
        self.monuments   = []          # [(region, name, tier, era)]
        self.artifacts   = []          # [(type_name, region)]
        self.patrons     = 0
        self.heritage_draws = 0

    def total_goods(self):
        return sum(self.goods.values())

    def can_afford(self, cost):
        for g, n in cost.items():
            if self.goods[g] < n:
                return False
        return True

    def pay(self, cost):
        for g, n in cost.items():
            self.goods[g] -= n

    def apply_hand_limit(self):
        while self.total_goods() > HAND_LIMIT:
            # discard the good the player has most of (heuristic)
            worst = max(GOOD_TYPES, key=lambda g: self.goods[g])
            self.goods[worst] -= 1

    # ── scoring ──
    def score(self):
        pts = 0
        # monuments
        pts += len(self.monuments) * 3
        # regional monument bonuses
        rc = Counter(r for r,_,_,_ in self.monuments)
        for r, c in rc.items():
            if c >= 5:   pts += 8
            elif c >= 3: pts += 3
        # era set
        eras = set(e for _,_,_,e in self.monuments)
        if {"Ancient","Medieval","Modern"} <= eras:
            pts += 5
        # artifacts (3 pts each, up from 2)
        pts += len(self.artifacts) * 3
        # artifact type set (4 same type, all regions) — 8 pts
        type_counts = Counter(t for t,_ in self.artifacts)
        for t, c in type_counts.items():
            if c >= 4:
                pts += 8
        # artifact region set (4 different types from 1 region) — 6 pts
        art_by_region = defaultdict(set)
        for t, r in self.artifacts:
            art_by_region[r].add(t)
        for r, tset in art_by_region.items():
            if len(tset) >= 4:
                pts += 6
        # patrons (2 pts each)
        pts += self.patrons * 2
        # diversity bonus: having both 2+ monuments and 2+ artifacts = +5
        if len(self.monuments) >= 2 and len(self.artifacts) >= 2:
            pts += 5
        return pts


# ─── GAME ENGINE ──────────────────────────────────────────────────────────────

def simulate_game(num_players, max_rounds, strategies_order):
    """
    Play one game.  Returns (rounds_played, winner_pid, winner_strategy, scores_list).
    """
    # starting goods by seat: P0=3, P1=3, P2=4, P3=4, P4=5, P5=5
    sg = [3, 3, 4, 4, 5, 5]
    players = [Player(i, strategies_order[i], sg[i]) for i in range(num_players)]

    claimed = set()            # (region, monument_idx)
    heritage_remaining = 40    # simplified deck counter
    artifact_pool = []         # (type, region) unclaimed
    for r in REGIONS:
        for t in ARTIFACT_TYPES:
            artifact_pool.append((t, r))
    random.shuffle(artifact_pool)

    rounds_played = 0

    for rnd in range(max_rounds):
        rounds_played = rnd + 1
        for p in players:
            # ── DAWN: gain 1 good of current region ──
            cur_region = REGIONS[p.position // SPACES_PER_REG]
            p.goods[REGION_GOOD[cur_region]] += 1

            # ── ROLL ──
            move_roll  = random.randint(1, 6)
            action_die = random.choice(ACTION_FACES)

            # ── MOVE ── (strategy chooses direction)
            cw  = (p.position + move_roll) % TOTAL_SPACES
            ccw = (p.position - move_roll) % TOTAL_SPACES

            if p.strategy == "monument_focus":
                # prefer direction with more unclaimed monuments on the way
                def unclaimed_monuments_ahead(start, direction, steps):
                    count = 0
                    pos = start
                    for _ in range(steps):
                        pos = (pos + direction) % TOTAL_SPACES
                        rg, st, mi = space_info(pos)
                        if st == "Monument" and mi is not None and (rg, mi) not in claimed:
                            count += 1
                    return count
                if unclaimed_monuments_ahead(p.position, 1, move_roll) >= \
                   unclaimed_monuments_ahead(p.position, -1, move_roll):
                    p.position = cw
                else:
                    p.position = ccw

            elif p.strategy == "artifact_focus":
                # prefer heritage spaces (2x weight) but also consider unclaimed monuments
                def weighted_ahead(start, direction, steps):
                    count = 0
                    pos = start
                    for _ in range(steps):
                        pos = (pos + direction) % TOTAL_SPACES
                        rg, st, mi = space_info(pos)
                        if st == "Heritage":
                            count += 2
                        elif st == "Monument" and mi is not None and (rg, mi) not in claimed:
                            count += 1
                    return count
                if weighted_ahead(p.position, 1, move_roll) >= \
                   weighted_ahead(p.position, -1, move_roll):
                    p.position = cw
                else:
                    p.position = ccw
            else:
                # balanced: prefer direction with most useful spaces (monument or heritage)
                def useful_ahead(start, direction, steps):
                    count = 0
                    pos = start
                    for _ in range(steps):
                        pos = (pos + direction) % TOTAL_SPACES
                        rg, st, mi = space_info(pos)
                        if st == "Monument" and mi is not None and (rg, mi) not in claimed:
                            count += 1
                        elif st == "Heritage":
                            count += 1
                    return count
                if useful_ahead(p.position, 1, move_roll) >= \
                   useful_ahead(p.position, -1, move_roll):
                    p.position = cw
                else:
                    p.position = ccw

            region, stype, mi = space_info(p.position)

            # ── HARVEST ──
            if stype == "Bazaar":
                p.goods[REGION_GOOD[region]] += 2
            elif stype == "Heritage" and heritage_remaining > 0:
                heritage_remaining -= 1
                p.heritage_draws += 1
                # 40% chance artifact, 40% event (ignored), 20% patron
                roll = random.random()
                if roll < 0.40 and artifact_pool:
                    art = artifact_pool.pop()
                    p.artifacts.append(art)
                elif roll < 0.80:
                    # event: 50/50 gain 1-2 goods or lose 1 good
                    if random.random() < 0.6:
                        p.goods[random.choice(GOOD_TYPES)] += random.randint(1, 2)
                    else:
                        g = random.choice([x for x in GOOD_TYPES if p.goods[x] > 0] or GOOD_TYPES)
                        p.goods[g] = max(0, p.goods[g] - 1)
                else:
                    p.patrons += 1
            elif stype == "Festival":
                for pl in players:
                    r2 = REGIONS[pl.position // SPACES_PER_REG]
                    pl.goods[REGION_GOOD[r2]] += 1

            # ── BONUS (action die) ──
            build_discount = 0
            bank_rate = 3          # default 3:1
            if action_die == "Build":
                build_discount = 1
            elif action_die == "Trade":
                bank_rate = 2      # 2:1 this turn
            elif action_die == "Heritage":
                if heritage_remaining > 0:
                    heritage_remaining -= 1
                    p.heritage_draws += 1
                    roll = random.random()
                    if roll < 0.40 and artifact_pool:
                        p.artifacts.append(artifact_pool.pop())
                    elif roll < 0.80:
                        if random.random() < 0.6:
                            p.goods[random.choice(GOOD_TYPES)] += random.randint(1, 2)
                        else:
                            g = random.choice([x for x in GOOD_TYPES if p.goods[x] > 0] or GOOD_TYPES)
                            p.goods[g] = max(0, p.goods[g] - 1)
                    else:
                        p.patrons += 1
            elif action_die == "Festival":
                for pl in players:
                    r2 = REGIONS[pl.position // SPACES_PER_REG]
                    pl.goods[REGION_GOOD[r2]] += 1

            # ── MARKET (simplified: try 1 bank trade if useful) ──
            # heuristic: if player needs a specific good for a monument on their space,
            # try to bank-trade for it
            if stype == "Monument" and mi is not None and (region, mi) not in claimed:
                mon = MONUMENTS[region][mi]
                cost = dict(mon[2])  # copy
                if build_discount:
                    # remove cheapest good from cost
                    if cost:
                        cheapest_key = min(cost, key=lambda k: cost[k])
                        cost[cheapest_key] -= 1
                        if cost[cheapest_key] <= 0:
                            del cost[cheapest_key]

                # try bank trades to fill gaps (up to 2 trades)
                for _ in range(2):
                    missing = {g: n - p.goods[g] for g, n in cost.items() if p.goods[g] < n}
                    if not missing:
                        break
                    need_good = max(missing, key=lambda g: missing[g])
                    # find a good to sell
                    surplus = {g: p.goods[g] - cost.get(g, 0) for g in GOOD_TYPES if p.goods[g] - cost.get(g, 0) >= bank_rate}
                    if surplus:
                        sell_good = max(surplus, key=lambda g: surplus[g])
                        p.goods[sell_good] -= bank_rate
                        p.goods[need_good] += 1

            # ── BUILD ──
            if stype == "Monument" and mi is not None and (region, mi) not in claimed:
                mon = MONUMENTS[region][mi]
                cost = dict(mon[2])
                if build_discount:
                    if cost:
                        cheapest_key = min(cost, key=lambda k: cost[k])
                        cost[cheapest_key] -= 1
                        if cost[cheapest_key] <= 0:
                            del cost[cheapest_key]

                if all(p.goods[g] >= n for g, n in cost.items()):
                    # decide whether to buy
                    should_buy = True
                    if p.strategy == "artifact_focus" and mon[1] >= 2:
                        # artifact_focus skips Tier 2+ unless flush with goods
                        if p.total_goods() < 5:
                            should_buy = False
                    if should_buy:
                        for g, n in cost.items():
                            p.goods[g] -= n
                        p.monuments.append((region, mon[0], mon[1], mon[3]))
                        claimed.add((region, mi))

            # ── DUSK ──
            p.apply_hand_limit()

        # ── ROUND-END checks ──
        regions_full = sum(
            1 for reg in REGIONS
            if sum(1 for (r, m) in claimed if r == reg) >= 5
        )
        if regions_full >= 2:
            break
        if heritage_remaining <= 0:
            break

    # ── FINAL SCORING ──
    # trade-goods bonus: player with most remaining goods gets +3
    goods_counts = [(p.pid, p.total_goods()) for p in players]
    goods_counts.sort(key=lambda x: -x[1])
    most_goods_pid = goods_counts[0][0]
    # ties: each tied player gets +2 (partial)
    top_goods = goods_counts[0][1]
    tied_goods_pids = [pid for pid, gc in goods_counts if gc == top_goods]

    results = []
    for p in players:
        s = p.score()
        if len(tied_goods_pids) == 1 and p.pid == most_goods_pid:
            s += 3
        elif p.pid in tied_goods_pids and len(tied_goods_pids) > 1:
            s += 2
        results.append((p.pid, s, p.strategy, len(p.monuments)))

    # sort: highest score → most monuments → latest seat (tiebreaker)
    results.sort(key=lambda x: (-x[1], -x[3], -x[0]))
    winner_pid = results[0][0]
    winner_strat = results[0][2]

    return rounds_played, winner_pid, winner_strat, [(r[0], r[1]) for r in results]


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    random.seed(42)

    total_rounds      = 0
    wins_by_seat      = Counter()
    wins_by_strategy  = Counter()
    scores_by_seat    = defaultdict(list)
    scores_by_strat   = defaultdict(list)
    game_lengths      = []
    total_monuments   = []

    num_players = 3

    for sim in range(NUM_SIMS):
        # randomise strategy assignment to decouple seat and strategy
        strats = list(STRATEGIES)
        random.shuffle(strats)

        rl, wp, ws, scores = simulate_game(num_players, 15, strats)
        total_rounds += rl
        game_lengths.append(rl)
        wins_by_seat[wp] += 1
        wins_by_strategy[ws] += 1

        for pid, sc in scores:
            scores_by_seat[pid].append(sc)
            scores_by_strat[strats[pid]].append(sc)

    # ── REPORT ──
    print("=" * 65)
    print("  DHAROHAR -- Simulation Report  ({:,} games, {} players)".format(NUM_SIMS, num_players))
    print("=" * 65)

    avg_len = total_rounds / NUM_SIMS
    min_len = min(game_lengths)
    max_len = max(game_lengths)
    print(f"\n  Average game length : {avg_len:.2f} rounds")
    print(f"  Min / Max           : {min_len} / {max_len} rounds")

    # Distribution of game length
    from collections import Counter as C2
    len_dist = C2(game_lengths)
    print("\n  Game-length distribution:")
    for l in sorted(len_dist):
        pct = len_dist[l] / NUM_SIMS * 100
        bar = "#" * int(pct / 2)
        print(f"    {l:>2} rounds : {pct:5.1f}%  {bar}")

    print(f"\n  Win rate by seat position:")
    for seat in range(num_players):
        wr = wins_by_seat[seat] / NUM_SIMS * 100
        avg = sum(scores_by_seat[seat]) / len(scores_by_seat[seat])
        print(f"    Seat {seat+1} : {wr:5.1f}% wins   (avg score {avg:.1f})")

    print(f"\n  Win rate by strategy:")
    for st in STRATEGIES:
        wr = wins_by_strategy[st] / NUM_SIMS * 100
        avg = sum(scores_by_strat[st]) / len(scores_by_strat[st]) if scores_by_strat[st] else 0
        print(f"    {st:<18s} : {wr:5.1f}% wins   (avg score {avg:.1f})")

    # ── BALANCE VERDICT ──
    print("\n" + "─" * 65)
    seat_rates = [wins_by_seat[s] / NUM_SIMS for s in range(num_players)]
    seat_diff  = max(seat_rates) - min(seat_rates)
    if seat_diff < 0.05:
        print("  ✓ Seat-position balance: PASS  (max diff {:.1f}%)".format(seat_diff*100))
    else:
        print("  ⚠ Seat-position balance: MARGINAL  (max diff {:.1f}%)".format(seat_diff*100))

    strat_rates = {st: wins_by_strategy[st] / NUM_SIMS for st in STRATEGIES}
    strat_diff  = max(strat_rates.values()) - min(strat_rates.values())
    if strat_diff < 0.10:
        print("  ✓ Strategy balance     : PASS  (max diff {:.1f}%)".format(strat_diff*100))
    elif strat_diff < 0.15:
        print("  ⚠ Strategy balance     : MARGINAL  (max diff {:.1f}%)".format(strat_diff*100))
    else:
        print("  ✗ Strategy balance     : NEEDS FIX (max diff {:.1f}%)".format(strat_diff*100))

    # ending condition analysis
    early = sum(1 for l in game_lengths if l < 15)
    print(f"\n  Games ending early   : {early} ({early/NUM_SIMS*100:.1f}%)")
    print(f"  Games reaching R15   : {NUM_SIMS-early} ({(NUM_SIMS-early)/NUM_SIMS*100:.1f}%)")
    print("  ✓ All games terminated (hard round cap at 15).")

    print("\n" + "=" * 65)
    print("  Simulation complete.")
    print("=" * 65)


if __name__ == "__main__":
    main()
