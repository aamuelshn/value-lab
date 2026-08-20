from src.valuation import estimate_batter, estimate_pitcher


def batter(**overrides):
    data = {"age": 27, "plate_appearances": 620, "hits": 160, "home_runs": 28, "runs": 88, "rbi": 92, "walks": 65, "strikeouts": 135, "stolen_bases": 12, "ops": .835}
    return estimate_batter(data | overrides)


def pitcher(**overrides):
    data = {"age": 28, "games": 31, "innings_pitched": 175, "era": 3.45, "strikeouts": 190, "walks": 52, "home_runs_allowed": 20, "wins": 13, "saves": 0}
    return estimate_pitcher(data | overrides)


def test_better_ops_increases_batter_value():
    assert batter(ops=1.05).midpoint > batter(ops=.650).midpoint


def test_playing_time_increases_confidence_and_value():
    assert batter(plate_appearances=650).midpoint > batter(plate_appearances=150).midpoint


def test_better_era_increases_pitcher_value():
    assert pitcher(era=2.20).midpoint > pitcher(era=5.80).midpoint


def test_pitcher_rates_are_based_on_innings():
    assert pitcher(innings_pitched=180, strikeouts=210).midpoint > pitcher(innings_pitched=180, strikeouts=90).midpoint


def test_ranges_surround_midpoint():
    result = batter()
    assert result.low <= result.midpoint <= result.high


def test_estimates_respect_model_floor():
    assert batter(age=45, plate_appearances=10, hits=0, home_runs=0, runs=0, rbi=0, walks=0, strikeouts=10, stolen_bases=0, ops=.3).low >= 750_000
