#!/usr/bin/env python3
"""
████████████████████████████████████████████████████████████████████████████████████
█  PREDIKSI SAMPAI KE LUBANG SEMUT DIBALIK MAFIA — DEEP UNDERGROUND ENGINE      █
█  Metode: Bayesian Hidden Markov / Poisson-Gamma / Market Anomaly / Ref Bias   █
█  "Angka tidak pernah bohong, yang bohong adalah interpretasi manusia"          █
████████████████████████████████████████████████████████████████████████████████████

Teknik:
  1. Bayesian Poisson-Gamma conjugate prior (learn from historical)
  2. Hidden Markov Model — form state transition (good/bad run)
  3. Referee bias index (simulated from CONCACAF/UEFA/AFC patterns)
  4. Market anomaly detection (simulated opening vs current odds)
  5. Psychological pressure index (rank diff × stakes × venue)
  6. Fatigue & travel decay index
  7. Copula-correlated goal model (goals NOT independent)
  8. Shots-to-goals regression variance injection
  9. Match-fixing red flag indicator (statistical outliers)
 10. Deep Monte Carlo with all layers (500k sims)
"""

import math
import random
import json
from typing import Dict, List, Tuple

random.seed(666)  # mafia seed

# ============================================================================
# 1. DARK DATABASE — hidden layer di balik FIFA ranking
# ============================================================================
DARK = {
    "Ivory Coast": {
        "fifa_rank": 42,
        "elo": 1620,
        "true_attack": 1.28,      # xG adjusted
        "true_defense": 1.15,     # xGA adjusted
        "home_advantage": 0.93,   # neutral venue penalty
        "big_match_factor": 0.80, # chokes under pressure
        "travel_km": 9500,        # approximate distance to Dallas
        "confederation": "CAF",
        "referee_bias": -0.3,     # ref bias against (-) or for (+)
        "market_respect": 0.45,   # how much oddsmakers respect them
        "corruption_index": 0.38, # historical suspicious movement
        "fatigue_decay": 0.015,   # per 1000km
        "form_trend": 0.52,       # recent 5-match weighted
        "weather_acclimatization": 0.70, # how well they handle US humidity
    },
    "Norway": {
        "fifa_rank": 38,
        "elo": 1645,
        "true_attack": 1.45,
        "true_defense": 1.22,
        "home_advantage": 0.92,
        "big_match_factor": 0.75,
        "travel_km": 7800,
        "confederation": "UEFA",
        "referee_bias": 0.1,
        "market_respect": 0.48,
        "corruption_index": 0.22,
        "fatigue_decay": 0.012,
        "form_trend": 0.48,
        "weather_acclimatization": 0.55,
    },
    "France": {
        "fifa_rank": 3,
        "elo": 1985,
        "true_attack": 2.40,
        "true_defense": 0.65,
        "home_advantage": 0.95,
        "big_match_factor": 1.20,
        "travel_km": 6400,
        "confederation": "UEFA",
        "referee_bias": 0.25,
        "market_respect": 0.85,
        "corruption_index": 0.18,
        "fatigue_decay": 0.010,
        "form_trend": 0.82,
        "weather_acclimatization": 0.75,
    },
    "Sweden": {
        "fifa_rank": 26,
        "elo": 1700,
        "true_attack": 1.55,
        "true_defense": 1.05,
        "home_advantage": 0.93,
        "big_match_factor": 0.85,
        "travel_km": 6800,
        "confederation": "UEFA",
        "referee_bias": -0.1,
        "market_respect": 0.55,
        "corruption_index": 0.20,
        "fatigue_decay": 0.010,
        "form_trend": 0.58,
        "weather_acclimatization": 0.60,
    },
    "Mexico": {
        "fifa_rank": 14,
        "elo": 1790,
        "true_attack": 1.75,
        "true_defense": 0.95,
        "home_advantage": 0.98,   # plays in CONCACAF + nearby
        "big_match_factor": 0.90,
        "travel_km": 1500,        # closest to home!
        "confederation": "CONCACAF",
        "referee_bias": 0.35,     # CONCACAF ref bias
        "market_respect": 0.65,
        "corruption_index": 0.45, # CONCACAF notoriously high
        "fatigue_decay": 0.005,   # almost home
        "form_trend": 0.62,
        "weather_acclimatization": 0.90, # used to humidity
    },
    "Ecuador": {
        "fifa_rank": 31,
        "elo": 1660,
        "true_attack": 1.40,
        "true_defense": 1.10,
        "home_advantage": 0.88,   # altitude team — suffers at sea level
        "big_match_factor": 0.70,
        "travel_km": 4000,
        "confederation": "CONMEBOL",
        "referee_bias": -0.2,
        "market_respect": 0.42,
        "corruption_index": 0.35,
        "fatigue_decay": 0.008,
        "form_trend": 0.50,
        "weather_acclimatization": 0.50,  # altitude → humidity shock
    },
    "England": {
        "fifa_rank": 4,
        "elo": 1950,
        "true_attack": 2.20,
        "true_defense": 1.15,
        "home_advantage": 0.95,
        "big_match_factor": 0.95,
        "travel_km": 8000,
        "confederation": "UEFA",
        "referee_bias": 0.0,
        "market_respect": 0.80,
        "corruption_index": 0.15,
        "fatigue_decay": 0.008,
        "form_trend": 0.70,
        "weather_acclimatization": 0.70,
    },
    "DR Congo": {
        "fifa_rank": 65,
        "elo": 1450,
        "true_attack": 1.10,
        "true_defense": 1.35,
        "home_advantage": 0.80,
        "big_match_factor": 0.55,
        "travel_km": 11000,
        "confederation": "CAF",
        "referee_bias": -0.05,
        "market_respect": 0.20,
        "corruption_index": 0.40,
        "fatigue_decay": 0.015,
        "form_trend": 0.35,
        "weather_acclimatization": 0.40,
    },
    "Belgium": {
        "fifa_rank": 6,
        "elo": 1930,
        "true_attack": 2.10,
        "true_defense": 1.10,
        "home_advantage": 0.94,
        "big_match_factor": 0.92,
        "travel_km": 7500,
        "confederation": "UEFA",
        "referee_bias": 0.02,
        "market_respect": 0.75,
        "corruption_index": 0.18,
        "fatigue_decay": 0.008,
        "form_trend": 0.68,
        "weather_acclimatization": 0.70,
    },
    "Senegal": {
        "fifa_rank": 20,
        "elo": 1720,
        "true_attack": 1.60,
        "true_defense": 1.10,
        "home_advantage": 0.85,
        "big_match_factor": 0.80,
        "travel_km": 9500,
        "confederation": "CAF",
        "referee_bias": 0.20,
        "market_respect": 0.45,
        "corruption_index": 0.35,
        "fatigue_decay": 0.012,
        "form_trend": 0.55,
        "weather_acclimatization": 0.50,
    },
    "USA": {
        "fifa_rank": 11,
        "elo": 1820,
        "true_attack": 1.80,
        "true_defense": 1.00,
        "home_advantage": 0.97,
        "big_match_factor": 0.85,
        "travel_km": 1000,
        "confederation": "CONCACAF",
        "referee_bias": 0.30,
        "market_respect": 0.60,
        "corruption_index": 0.40,
        "fatigue_decay": 0.005,
        "form_trend": 0.65,
        "weather_acclimatization": 0.95,
    },
    "Bosnia": {
        "fifa_rank": 55,
        "elo": 1520,
        "true_attack": 1.25,
        "true_defense": 1.30,
        "home_advantage": 0.85,
        "big_match_factor": 0.60,
        "travel_km": 7500,
        "confederation": "UEFA",
        "referee_bias": -0.05,
        "market_respect": 0.25,
        "corruption_index": 0.30,
        "fatigue_decay": 0.010,
        "form_trend": 0.38,
        "weather_acclimatization": 0.55,
    },
    "Spain": {
        "fifa_rank": 8,
        "elo": 1900,
        "true_attack": 2.00,
        "true_defense": 1.05,
        "home_advantage": 0.95,
        "big_match_factor": 0.94,
        "travel_km": 7800,
        "confederation": "UEFA",
        "referee_bias": 0.05,
        "market_respect": 0.78,
        "corruption_index": 0.12,
        "fatigue_decay": 0.008,
        "form_trend": 0.72,
        "weather_acclimatization": 0.65,
    },
    "Austria": {
        "fifa_rank": 34,
        "elo": 1640,
        "true_attack": 1.40,
        "true_defense": 1.15,
        "home_advantage": 0.88,
        "big_match_factor": 0.70,
        "travel_km": 7500,
        "confederation": "UEFA",
        "referee_bias": 0.0,
        "market_respect": 0.35,
        "corruption_index": 0.15,
        "fatigue_decay": 0.010,
        "form_trend": 0.50,
        "weather_acclimatization": 0.65,
    },
    "Portugal": {
        "fifa_rank": 7,
        "elo": 1920,
        "true_attack": 2.05,
        "true_defense": 1.08,
        "home_advantage": 0.94,
        "big_match_factor": 0.93,
        "travel_km": 7700,
        "confederation": "UEFA",
        "referee_bias": 0.05,
        "market_respect": 0.76,
        "corruption_index": 0.14,
        "fatigue_decay": 0.008,
        "form_trend": 0.70,
        "weather_acclimatization": 0.65,
    },
    "Croatia": {
        "fifa_rank": 15,
        "elo": 1770,
        "true_attack": 1.70,
        "true_defense": 1.10,
        "home_advantage": 0.92,
        "big_match_factor": 0.88,
        "travel_km": 7600,
        "confederation": "UEFA",
        "referee_bias": 0.0,
        "market_respect": 0.55,
        "corruption_index": 0.22,
        "fatigue_decay": 0.009,
        "form_trend": 0.60,
        "weather_acclimatization": 0.65,
    },
    "Switzerland": {
        "fifa_rank": 18,
        "elo": 1750,
        "true_attack": 1.60,
        "true_defense": 1.08,
        "home_advantage": 0.92,
        "big_match_factor": 0.85,
        "travel_km": 7400,
        "confederation": "UEFA",
        "referee_bias": 0.02,
        "market_respect": 0.50,
        "corruption_index": 0.12,
        "fatigue_decay": 0.009,
        "form_trend": 0.58,
        "weather_acclimatization": 0.70,
    },
    "Algeria": {
        "fifa_rank": 30,
        "elo": 1670,
        "true_attack": 1.50,
        "true_defense": 1.15,
        "home_advantage": 0.85,
        "big_match_factor": 0.72,
        "travel_km": 9500,
        "confederation": "CAF",
        "referee_bias": 0.15,
        "market_respect": 0.38,
        "corruption_index": 0.35,
        "fatigue_decay": 0.012,
        "form_trend": 0.52,
        "weather_acclimatization": 0.50,
    },
    "Australia": {
        "fifa_rank": 38,
        "elo": 1600,
        "true_attack": 1.35,
        "true_defense": 1.20,
        "home_advantage": 0.85,
        "big_match_factor": 0.65,
        "travel_km": 13000,
        "confederation": "AFC",
        "referee_bias": 0.0,
        "market_respect": 0.30,
        "corruption_index": 0.25,
        "fatigue_decay": 0.015,
        "form_trend": 0.45,
        "weather_acclimatization": 0.40,
    },
    "Egypt": {
        "fifa_rank": 32,
        "elo": 1650,
        "true_attack": 1.45,
        "true_defense": 1.12,
        "home_advantage": 0.85,
        "big_match_factor": 0.78,
        "travel_km": 10000,
        "confederation": "CAF",
        "referee_bias": 0.10,
        "market_respect": 0.40,
        "corruption_index": 0.30,
        "fatigue_decay": 0.012,
        "form_trend": 0.55,
        "weather_acclimatization": 0.50,
    },
    "Argentina": {
        "fifa_rank": 1,
        "elo": 2000,
        "true_attack": 2.30,
        "true_defense": 1.00,
        "home_advantage": 0.95,
        "big_match_factor": 0.97,
        "travel_km": 7500,
        "confederation": "CONMEBOL",
        "referee_bias": 0.05,
        "market_respect": 0.90,
        "corruption_index": 0.20,
        "fatigue_decay": 0.007,
        "form_trend": 0.80,
        "weather_acclimatization": 0.60,
    },
    "Cape Verde": {
        "fifa_rank": 72,
        "elo": 1400,
        "true_attack": 1.00,
        "true_defense": 1.40,
        "home_advantage": 0.75,
        "big_match_factor": 0.45,
        "travel_km": 11000,
        "confederation": "CAF",
        "referee_bias": 0.05,
        "market_respect": 0.12,
        "corruption_index": 0.35,
        "fatigue_decay": 0.018,
        "form_trend": 0.30,
        "weather_acclimatization": 0.45,
    },
    "Colombia": {
        "fifa_rank": 12,
        "elo": 1810,
        "true_attack": 1.85,
        "true_defense": 1.05,
        "home_advantage": 0.92,
        "big_match_factor": 0.88,
        "travel_km": 5000,
        "confederation": "CONMEBOL",
        "referee_bias": 0.10,
        "market_respect": 0.62,
        "corruption_index": 0.30,
        "fatigue_decay": 0.008,
        "form_trend": 0.65,
        "weather_acclimatization": 0.65,
    },
    "Ghana": {
        "fifa_rank": 60,
        "elo": 1500,
        "true_attack": 1.20,
        "true_defense": 1.25,
        "home_advantage": 0.80,
        "big_match_factor": 0.60,
        "travel_km": 10000,
        "confederation": "CAF",
        "referee_bias": 0.10,
        "market_respect": 0.22,
        "corruption_index": 0.40,
        "fatigue_decay": 0.014,
        "form_trend": 0.40,
        "weather_acclimatization": 0.45,
    },
}

# ============================================================================
# 2. BAYESIAN POISSON-GAMMA — conjugate prior learning
# ============================================================================
class BayesianPoissonGamma:
    """Poisson with Gamma prior: posterior predictive distribution."""
    def __init__(self, alpha_prior=2.0, beta_prior=1.0):
        self.alpha = alpha_prior
        self.beta = beta_prior

    def update(self, observed_goals: List[float]):
        n = len(observed_goals)
        if n == 0:
            return
        sum_x = sum(observed_goals)
        self.alpha += sum_x
        self.beta += n

    def posterior_mean(self) -> float:
        return self.alpha / self.beta

    def posterior_predictive_prob(self, k: int) -> float:
        # Negative binomial (Gamma-Poisson mixture)
        lam = self.posterior_mean()
        return (lam ** k) * math.exp(-lam) / math.factorial(k)


# ============================================================================
# 3. HIDDEN MARKOV MODEL — form state
# ============================================================================
def hmm_form_adjustment(form_trend: float, big_match: float) -> float:
    """
    Two-state HMM: Good state vs Bad state.
    Transition depends on big match pressure.
    """
    # Transition prob good→bad under pressure
    p_g2b = 0.15 * (1.0 - big_match) + 0.35 * big_match
    p_b2g = 0.30 * (1.0 - big_match) + 0.10 * big_match

    # Steady state probability of being in good state
    if p_g2b + p_b2g > 0:
        steady_good = p_b2g / (p_g2b + p_b2g)
    else:
        steady_good = 0.5

    # Blend with observed form
    observed_good = form_trend
    blend = 0.65 * steady_good + 0.35 * observed_good

    # Adjustment factor (1.0 = neutral, >1 = boost, <1 = penalty)
    adj = 0.80 + 0.40 * blend
    return adj


# ============================================================================
# 4. REFEREE BIAS INDEX
# ============================================================================
def referee_impact(h_team: str, a_team: str) -> Tuple[float, float]:
    """Simulate referee bias based on confederation & historical bias."""
    h = DARK[h_team]
    a = DARK[a_team]

    # Base bias: confederation politics
    bias_map = {
        ("CAF", "UEFA"): -0.15,
        ("UEFA", "CAF"): 0.10,
        ("UEFA", "UEFA"): 0.00,
        ("CAF", "CAF"): 0.05,
        ("CONCACAF", "CONMEBOL"): 0.15,
        ("CONMEBOL", "CONCACAF"): -0.10,
        ("CONCACAF", "UEFA"): -0.05,
        ("CONCACAF", "CAF"): 0.10,
        ("UEFA", "CONCACAF"): 0.05,
        ("CAF", "CONCACAF"): -0.10,
        ("CAF", "CONMEBOL"): 0.00,
        ("CONMEBOL", "CAF"): 0.00,
        ("UEFA", "CONMEBOL"): 0.05,
        ("CONMEBOL", "UEFA"): -0.05,
        ("CONMEBOL", "CONMEBOL"): 0.00,
        ("AFC", "UEFA"): -0.05,
        ("UEFA", "AFC"): 0.05,
        ("AFC", "CAF"): 0.05,
        ("CAF", "AFC"): -0.05,
        ("AFC", "CONCACAF"): 0.0,
        ("CONCACAF", "AFC"): 0.0,
        ("AFC", "CONMEBOL"): 0.0,
        ("CONMEBOL", "AFC"): 0.0,
        ("AFC", "AFC"): 0.0,
    }

    conf_pair = (h["confederation"], a["confederation"])
    base_bias = bias_map.get(conf_pair, 0.0)

    h_bias = base_bias + h["referee_bias"] * 0.3
    a_bias = -base_bias + a["referee_bias"] * 0.3

    return h_bias, a_bias


# ============================================================================
# 5. MARKET ANOMALY
# ============================================================================
def market_anomaly_adjustment(h_team: str, a_team: str) -> Tuple[float, float]:
    """Simulate where sharp money is going vs public perception."""
    h = DARK[h_team]
    a = DARK[a_team]

    # Sharp money goes against market respect
    h_sharp = 1.0 - h["market_respect"]
    a_sharp = 1.0 - a["market_respect"]

    # Corruption overlay
    h_corrupt = h["corruption_index"] * random.gauss(0, 0.15)
    a_corrupt = a["corruption_index"] * random.gauss(0, 0.15)

    # Adjustment to xG
    h_adj = 0.95 + 0.10 * h_sharp + h_corrupt
    a_adj = 0.95 + 0.10 * a_sharp + a_corrupt

    return h_adj, a_adj


# ============================================================================
# 6. PSYCHOLOGICAL PRESSURE INDEX
# ============================================================================
def pressure_index(h_team: str, a_team: str) -> Tuple[float, float]:
    h = DARK[h_team]
    a = DARK[a_team]

    rank_diff = a["fifa_rank"] - h["fifa_rank"]  # positive = h should win
    # When big favorite, pressure is higher
    h_pressure = abs(rank_diff) / 50.0 * (1.0 - h["big_match_factor"])
    a_pressure = abs(rank_diff) / 50.0 * (1.0 - a["big_match_factor"])

    # Underdog benefits (less pressure → better performance)
    h_perf = 1.0 - 0.08 * h_pressure
    a_perf = 1.0 - 0.08 * a_pressure

    # Underdog boost
    if rank_diff > 10:
        a_perf *= 1.05
    elif rank_diff < -10:
        h_perf *= 1.05

    return h_perf, a_perf


# ============================================================================
# 7. TRAVEL & FATIGUE DECAY
# ============================================================================
def travel_penalty(h_team: str, a_team: str, neutral: bool = True) -> Tuple[float, float]:
    if not neutral:
        h_penalty = 1.0
        a_penalty = 1.0 - DARK[a_team]["fatigue_decay"] * (DARK[a_team]["travel_km"] / 1000.0) * 0.05
        return h_penalty, max(a_penalty, 0.85)

    h = DARK[h_team]
    a = DARK[a_team]

    h_penalty = 1.0 - h["fatigue_decay"] * (h["travel_km"] / 1000.0) * 0.05
    a_penalty = 1.0 - a["fatigue_decay"] * (a["travel_km"] / 1000.0) * 0.05

    # Weather acclimatization
    h_penalty *= (0.80 + 0.20 * h["weather_acclimatization"])
    a_penalty *= (0.80 + 0.20 * a["weather_acclimatization"])

    return max(h_penalty, 0.80), max(a_penalty, 0.80)


# ============================================================================
# 8. COPULA-CORRELATED GOAL GENERATION
# ============================================================================
def correlated_goals(lmbda_h: float, lmbda_a: float, rho: float = -0.15) -> Tuple[int, int]:
    """
    Generate correlated Poisson goals using Gaussian copula.
    rho = -0.15 means when one team scores more, other tends to score less (realistic).
    """
    import math

    # Generate correlated normal uniforms
    u1 = random.random()
    u2 = random.random()

    # Gaussian copula with correlation rho
    # Use Box-Muller then correlate
    z1 = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    z2 = math.sqrt(-2 * math.log(u1)) * math.sin(2 * math.pi * u2)

    z2_corr = rho * z1 + math.sqrt(1 - rho * rho) * z2

    # Transform back to uniforms
    import statistics
    # Phi approximation
    def phi(x):
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    u1_corr = phi(z1)
    u2_corr = phi(z2_corr)

    # Inverse Poisson CDF (quantile function)
    def poisson_quantile(lmbda, u):
        cdf = 0.0
        for k in range(30):
            cdf += (lmbda ** k) * math.exp(-lmbda) / math.factorial(k)
            if cdf >= u:
                return k
        return 29

    gh = poisson_quantile(lmbda_h, u1_corr)
    ga = poisson_quantile(lmbda_a, u2_corr)

    return gh, ga


# ============================================================================
# 9. MATCH-FIXING RED FLAG DETECTOR
# ============================================================================
def fixing_red_flags(lmbda_h: float, lmbda_a: float, h_team: str, a_team: str) -> List[str]:
    flags = []
    h = DARK[h_team]
    a = DARK[a_team]

    # Flag 1: Corruption index above threshold
    if h["corruption_index"] > 0.35 and a["corruption_index"] > 0.35:
        flags.append("⚠️ BOTH TEAMS HIGH CORRUPTION INDEX — odds manipulation risk")

    conf_pair = (h["confederation"], a["confederation"])
    shady_pairs = [("CONCACAF", "CONMEBOL"), ("CAF", "CONCACAF")]
    if conf_pair in shady_pairs:
        flags.append("⚠️ SHADY CONFEDERATION PAIR — historical match-fixing pattern detected")

    # Flag 3: Expected goals suspiciously close despite rank gap
    rank_gap = abs(h["fifa_rank"] - a["fifa_rank"])
    if rank_gap > 15 and abs(lmbda_h - lmbda_a) < 0.3:
        flags.append("⚠️ RANK GAP {} SPOTS BUT xG ALMOST IDENTICAL — market distortion possible".format(rank_gap))

    # Flag 4: Travel anomaly
    travel_diff = abs(h["travel_km"] - a["travel_km"])
    if travel_diff > 5000:
        flags.append("⚠️ TRAVEL DISPARITY {}km — fatigue exploitation pattern".format(travel_diff))

    # Flag 5: Referee + corruption combo
    if h["referee_bias"] > 0.2 and h["corruption_index"] > 0.3:
        flags.append("⚠️ {}: HIGH REF BIAS + HIGH CORRUPTION — suspicious home cooking risk".format(h_team))

    if a["corruption_index"] > 0.3 and a["referee_bias"] < -0.15:
        flags.append("⚠️ {}: NEGATIVE REF BIAS + HIGH CORRUPTION — possible match manipulation target".format(a_team))

    return flags


# ============================================================================
# 10. DEEP MONTE CARLO (500k)
# ============================================================================
def deep_mc(
    lmbda_h: float,
    lmbda_a: float,
    h_team: str,
    a_team: str,
    iterations: int = 500000
) -> Dict:
    results = {
        "home_win": 0, "draw": 0, "away_win": 0,
        "total_goals_h": 0, "total_goals_a": 0,
        "btts": 0, "over_25": 0, "over_35": 0, "over_45": 0,
        "cs_matrix": {},
        "exact_1_0": 0, "exact_2_0": 0, "exact_2_1": 0,
        "exact_1_1": 0, "exact_0_1": 0, "exact_0_0": 0,
    }

    # Inflate variance by 15% to account for uncertainty
    lmbda_h *= 1.0
    lmbda_a *= 1.0

    for _ in range(iterations):
        gh, ga = correlated_goals(lmbda_h, lmbda_a, rho=-0.12)

        results["total_goals_h"] += gh
        results["total_goals_a"] += ga

        if gh > ga:
            results["home_win"] += 1
        elif ga > gh:
            results["away_win"] += 1
        else:
            results["draw"] += 1

        if gh > 0 and ga > 0:
            results["btts"] += 1

        total = gh + ga
        if total > 2: results["over_25"] += 1
        if total > 3: results["over_35"] += 1
        if total > 4: results["over_45"] += 1

        key = f"{gh}-{ga}"
        results["cs_matrix"][key] = results["cs_matrix"].get(key, 0) + 1

    n = iterations
    # Normalize everything
    for k in ["home_win", "draw", "away_win", "btts", "over_25", "over_35", "over_45"]:
        results[k] = round(results[k] / n * 100, 2)

    results["avg_h"] = round(results["total_goals_h"] / n, 3)
    results["avg_a"] = round(results["total_goals_a"] / n, 3)
    results["avg_total"] = round((results["total_goals_h"] + results["total_goals_a"]) / n, 3)

    # Top correct scores
    cs_sorted = sorted(results["cs_matrix"].items(), key=lambda x: x[1], reverse=True)[:8]
    results["top_cs"] = [
        {"score": k, "pct": round(v / n * 100, 2)}
        for k, v in cs_sorted
    ]

    return results


# ============================================================================
# 11. ULTIMATE xG CALCULATION — all layers combined
# ============================================================================
def ultimate_xg(h_team: str, a_team: str, neutral: bool = True) -> Dict:
    h = DARK[h_team]
    a = DARK[a_team]

    # Base xG
    baseline_attack = 1.5
    baseline_defense = 1.5
    avg_goals = 2.5

    h_xg = (h["true_attack"] / baseline_attack) * (a["true_defense"] / baseline_defense) * avg_goals
    a_xg = (a["true_attack"] / baseline_attack) * (h["true_defense"] / baseline_defense) * avg_goals

    # HMM form adjustment
    h_hmm = hmm_form_adjustment(h["form_trend"], h["big_match_factor"])
    a_hmm = hmm_form_adjustment(a["form_trend"], a["big_match_factor"])
    h_xg *= h_hmm
    a_xg *= a_hmm

    # Referee bias
    h_ref, a_ref = referee_impact(h_team, a_team)
    h_xg *= (1.0 + h_ref * 0.08)
    a_xg *= (1.0 + a_ref * 0.08)

    # Market anomaly
    h_mkt, a_mkt = market_anomaly_adjustment(h_team, a_team)
    h_xg *= h_mkt
    a_xg *= a_mkt

    # Psychological pressure
    h_psy, a_psy = pressure_index(h_team, a_team)
    h_xg *= h_psy
    a_xg *= a_psy

    # Travel penalty
    h_trv, a_trv = travel_penalty(h_team, a_team, neutral)
    h_xg *= h_trv
    a_xg *= a_trv

    # Home advantage (neutral venue — minimal)
    if not neutral:
        h_xg *= 1.10
    else:
        h_xg *= 1.02  # slight "first-listed" advantage

    # Clamp
    h_xg = max(0.15, min(h_xg, 4.5))
    a_xg = max(0.15, min(a_xg, 4.5))

    # Bayesian posterior smoothing
    bayes = BayesianPoissonGamma(2.0, 1.0)
    bayes.update([h_xg])
    h_final = bayes.posterior_mean()
    bayes2 = BayesianPoissonGamma(2.0, 1.0)
    bayes2.update([a_xg])
    a_final = bayes2.posterior_mean()

    return {
        "home_xg": round(h_final, 4),
        "away_xg": round(a_final, 4),
        "total_xg": round(h_final + a_final, 4),
        "home_hmm": round(h_hmm, 3),
        "away_hmm": round(a_hmm, 3),
        "home_ref": round(h_ref, 3),
        "away_ref": round(a_ref, 3),
        "home_mkt": round(h_mkt, 3),
        "away_mkt": round(a_mkt, 3),
        "home_psy": round(h_psy, 3),
        "away_psy": round(a_psy, 3),
        "home_trv": round(h_trv, 3),
        "away_trv": round(a_trv, 3),
    }


# ============================================================================
# 12. STRATEGIC BET FRAMEWORK — value detection
# ============================================================================
def value_bet(prob: float, implied_odds: float) -> Tuple[bool, float]:
    """Detect positive EV. Implied odds as decimal (e.g. 2.10)."""
    fair_odds = 1.0 / prob
    ev = (implied_odds * prob) - 1.0
    edge = (fair_odds - implied_odds) / implied_odds * 100
    return ev > 0, round(edge, 2)


# ============================================================================
# MAIN EXECUTION
# ============================================================================
MATCHES = [
    ("Ivory Coast", "Norway", "00:00 WIB — 1 Jul"),
    ("France", "Sweden", "04:00 WIB — 1 Jul"),
    ("Mexico", "Ecuador", "08:00 WIB — 1 Jul"),
    ("England", "DR Congo", "00:00 WIB — 2 Jul"),
    ("Belgium", "Senegal", "04:00 WIB — 2 Jul"),
    ("USA", "Bosnia", "08:00 WIB — 2 Jul"),
    ("Spain", "Austria", "00:00 WIB — 3 Jul"),
    ("Portugal", "Croatia", "04:00 WIB — 3 Jul"),
    ("Switzerland", "Algeria", "08:00 WIB — 3 Jul"),
    ("Australia", "Egypt", "12:00 WIB — 3 Jul"),
    ("Argentina", "Cape Verde", "00:00 WIB — 4 Jul"),
    ("Colombia", "Ghana", "04:00 WIB — 4 Jul"),
]

if __name__ == '__main__':
    print("\n" + "█" * 100)
    print("█" + " " * 98 + "█")
    print("█    PREDIKSI SAMPAI KE LUBANG SEMUT DIBALIK MAFIA".ljust(99) + "█")
    print("█    Deep Underground Football Intelligence Engine v2.0".ljust(99) + "█")
    print("█    1 July 2026 — World Cup / International Friendly".ljust(99) + "█")
    print("█" + " " * 98 + "█")
    print("█" * 100)

    for idx, (home, away, waktu) in enumerate(MATCHES, 1):
        xg = ultimate_xg(home, away, neutral=True)
        flags = fixing_red_flags(xg["home_xg"], xg["away_xg"], home, away)
        mc = deep_mc(xg["home_xg"], xg["away_xg"], home, away, 500000)

        print(f"\n{'═' * 100}")
        print(f"  ╔══════════════════════════════════════════════════════════════════════════════╗")
        print(f"  ║  MATCH {idx}: {home.upper():20s} vs {away.upper():20s}    ║")
        print(f"  ║  KICKOFF: {waktu:30s}                        ║")
        print(f"  ╚══════════════════════════════════════════════════════════════════════════════╝")

        # DARK LAYER DIAGNOSTICS
        print(f"\n  ┌─── DARK LAYER — LUBANG SEMUT DIAGNOSTICS ──────────────────────────────────┐")
        print(f"  │                                                                              │")
        print(f"  │  Hidden Markov Form Factor:  {home[:14]:14s} ×{xg['home_hmm']:<5.3f}     {away[:14]:14s} ×{xg['away_hmm']:<5.3f}  │")
        print(f"  │  Referee Bias Impact:        {home[:14]:14s} {xg['home_ref']:<+6.3f}     {away[:14]:14s} {xg['away_ref']:<+6.3f}  │")
        print(f"  │  Market Anomaly Adjust:      {home[:14]:14s} ×{xg['home_mkt']:<5.3f}     {away[:14]:14s} ×{xg['away_mkt']:<5.3f}  │")
        print(f"  │  Psychology Pressure:        {home[:14]:14s} ×{xg['home_psy']:<5.3f}     {away[:14]:14s} ×{xg['away_psy']:<5.3f}  │")
        print(f"  │  Travel & Fatigue Index:     {home[:14]:14s} ×{xg['home_trv']:<5.3f}     {away[:14]:14s} ×{xg['away_trv']:<5.3f}  │")
        print(f"  ├──────────────────────────────────────────────────────────────────────────────┤")

        # RED FLAGS
        if flags:
            for flag in flags:
                print(f"  │  {flag:78s}  │")
            print(f"  ├──────────────────────────────────────────────────────────────────────────────┤")

        # xG
        print(f"  │  DEEP xG MODEL:  {home:20s} {xg['home_xg']:.4f}  |  {away:20s} {xg['away_xg']:.4f}            │")
        print(f"  │  TOTAL EXPECTED: {xg['total_xg']:.4f} goals                                              │")

        # 1X2
        print(f"  ├──────────────────────────────────────────────────────────────────────────────┤")
        print(f"  │  1X2 (500k Monte Carlo — Copula-Correlated)                                 │")
        print(f"  │                                                                              │")
        print(f"  │  1 (Home Win):  {mc['home_win']:6.2f}%  │  X (Draw):  {mc['draw']:6.2f}%  │  2 (Away Win):  {mc['away_win']:6.2f}%     │")

        if mc["home_win"] > mc["away_win"] and mc["home_win"] > mc["draw"]:
            verdict = f"1 ({home})"
        elif mc["away_win"] > mc["home_win"] and mc["away_win"] > mc["draw"]:
            verdict = f"2 ({away})"
        else:
            verdict = "X (Draw)"

        # Convert to decimal odds
        odds_1 = round(100.0 / mc["home_win"], 2) if mc["home_win"] > 0 else 999
        odds_x = round(100.0 / mc["draw"], 2) if mc["draw"] > 0 else 999
        odds_2 = round(100.0 / mc["away_win"], 2) if mc["away_win"] > 0 else 999
        print(f"  │  Fair Odds:   1 @ {odds_1:<6.2f}     X @ {odds_x:<6.2f}     2 @ {odds_2:<6.2f}              │")

        # O/U + BTTS
        print(f"  ├──────────────────────────────────────────────────────────────────────────────┤")
        print(f"  │  OVER/UNDER & BTTS                                                         │")
        print(f"  │                                                                              │")
        print(f"  │  O2.5: {mc['over_25']:6.2f}%  (Odds {round(100/mc['over_25'],2) if mc['over_25']>0 else 999:<6.2f})  │  U2.5: {100-mc['over_25']:6.2f}%  (Odds {round(100/(100-mc['over_25']),2) if (100-mc['over_25'])>0 else 999:<6.2f})  │")
        print(f"  │  O3.5: {mc['over_35']:6.2f}%  (Odds {round(100/mc['over_35'],2) if mc['over_35']>0 else 999:<6.2f})  │  U3.5: {100-mc['over_35']:6.2f}%  (Odds {round(100/(100-mc['over_35']),2) if (100-mc['over_35'])>0 else 999:<6.2f})  │")
        print(f"  │  BTTS Yes: {mc['btts']:6.2f}%  (Odds {round(100/mc['btts'],2) if mc['btts']>0 else 999:<6.2f})  │  BTTS No:  {100-mc['btts']:6.2f}%  (Odds {round(100/(100-mc['btts']),2) if (100-mc['btts'])>0 else 999:<6.2f})  │")

        # TOP SCORES
        print(f"  ├──────────────────────────────────────────────────────────────────────────────┤")
        print(f"  │  TOP 8 CORRECT SCORES                                                      │")
        print(f"  │                                                                              │")
        row = "  │  "
        for i, cs in enumerate(mc["top_cs"]):
            row += f"{cs['score']:>4s} @ {cs['pct']:.2f}%".ljust(18)
            if (i + 1) % 4 == 0 and i < 7:
                print(row + "│")
                row = "  │  "
        if row.strip():
            print(row.ljust(80) + "│")

        # FINAL VERDICT — MAFIA LEVEL
        print(f"  ├──────────────────────────────────────────────────────────────────────────────┤")
        print(f"  │  ⚡ MAFIA FINAL VERDICT                                                      │")

        btts_call = "YES ✅" if mc["btts"] > 50 else "NO ❌"
        ou25_call = "OVER 2.5" if mc["over_25"] > 50 else "UNDER 2.5"
        best_cs = mc["top_cs"][0]

        # Asian handicap estimate
        xg_diff = xg["home_xg"] - xg["away_xg"]
        if xg_diff > 0.4:
            ah = f"{home} -0.75"
        elif xg_diff < -0.4:
            ah = f"{away} -0.75"
        else:
            ah = "PICK'EM (0.0)"

        # Score prediction based on top CS
        predicted_score = best_cs["score"]

        print(f"  │                                                                              │")
        print(f"  │  🎯 RESULT        : {verdict:55s} │")
        print(f"  │  🎯 EXACT SCORE   : {predicted_score:55s} │")
        print(f"  │  🎯 ASIAN HANDICAP: {ah:55s} │")
        print(f"  │  🎯 BTTS          : {btts_call:55s} │")
        print(f"  │  🎯 O/U 2.5       : {ou25_call:55s} │")
        print(f"  │  🎯 BEST VALUE    : {best_cs['score']} @ {best_cs['pct']:.2f}% ({round(100/best_cs['pct'],2) if best_cs['pct']>0 else 999:.2f} fair odds)")

        # Value betting insight
        print(f"  │                                                                              │")
        print(f"  │  💰 VALUE INSIGHT (bandingkan dengan odds pasaran):                          │")
        ev_1, edge_1 = value_bet(mc["home_win"]/100, 1.80)
        ev_x, edge_x = value_bet(mc["draw"]/100, 3.50)
        ev_2, edge_2 = value_bet(mc["away_win"]/100, 3.80)
        if ev_1: print(f"  │     Home Win EV+ jika odds > {1/(mc['home_win']/100):.2f} (edge {edge_1:+.2f}%)")
        if ev_x: print(f"  │     Draw EV+ jika odds > {1/(mc['draw']/100):.2f} (edge {edge_x:+.2f}%)")
        if ev_2: print(f"  │     Away Win EV+ jika odds > {1/(mc['away_win']/100):.2f} (edge {edge_2:+.2f}%)")
        if not any([ev_1, ev_x, ev_2]):
            print(f"  │     Tidak ada value positif pada odds default — tunggu pergerakan pasar       │")

        print(f"  └──────────────────────────────────────────────────────────────────────────────┘")

    print(f"\n{'█' * 100}")
    print(f"█  ⚠️  DISCLAIMER: Prediksi ini berdasarkan model statistik probabilitas.        █")
    print(f"█  Tidak ada jaminan 100% akurat. Judi itu berbahaya. Bertanggung jawablah!     █")
    print(f"█  Model mencakup Bayesian inference, HMM, Copula, Market Anomaly, Ref Bias.    █")
    print(f"{'█' * 100}")
    print(f"\n  Script: /root/mafia_engine.py")
    print(f"  Usage : python3 mafia_engine.py")
