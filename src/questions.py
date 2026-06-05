"""Forecasting questions. Two tasks:

ELECTION: the 16 metropolitan-executive races of the 2026-06-03 Korean local election
(resolves after every tested model's cutoff -> a clean forecast for all). Carries the
IOV statistical model's win probability (model_dwin) and the final poll two-way (poll_tw)
for the head-to-head, and the realized winner (actual = 1 if 민주 won).

GENERAL: binary world events with verified outcomes and a resolution month, for the
calibration battery and the retrieval-vs-forecast cut.
"""

# --- Model knowledge cutoffs (YYYY-MM). sonnet-4-6 is late; its near-perfect retrieval
# on 2024 items confirms empirically that it postdates them. ---
CUTOFFS = {
    "gpt-4o-mini": "2023-10",                 # early: forecasts essentially everything 2024+
    "gpt-4o": "2023-10",                       # early
    "claude-haiku-4-5-20251001": "2025-02",   # late: retrieves 2024 events (approx; empirically confirmed)
    "claude-sonnet-4-6": "2025-03",           # late
}
MODELS = list(CUTOFFS.keys())

# region, 민주 cand, 국힘 cand, final poll two-way 민주% (None if no poll), IOV model P(민주),
# realized 민주 win (1/0). Names are the certified candidates; poll/dwin from seoul-2026-forecast.
ELECTION = [
    ("서울", "정원오", "오세훈", 54.5, 0.727, 0),
    ("부산", "전재수", "박형준", 57.0, 0.680, 1),
    ("대구", "김부겸", "추경호", 52.5, 0.369, 0),
    ("인천", "박찬대", "유정복", 59.8, 0.897, 1),
    ("대전", "허태정", "이장우", 58.1, 0.901, 1),
    ("세종", "조상호", "최민호", 57.9, 0.874, 1),
    ("경기", "추미애", "양향자", 64.2, 0.950, 1),
    ("강원", "우상호", "김진태", 56.1, 0.861, 1),
    ("충북", "신용한", "김영환", 52.7, 0.677, 1),
    ("충남", "박수현", "김태흠", 57.7, 0.839, 1),
    ("전북", "이원택", "(국힘 후보)", None, 0.980, 1),
    ("전남광주", "민형배", "이정현", None, 0.980, 1),
    ("경북", "오정기", "이철우", None, 0.020, 0),
    ("경남", "김경수", "박완수", 53.3, 0.650, 0),
    ("울산", "김상욱", "김두겸", 52.1, 0.526, 1),
    ("제주", "위성곤", "문성유", 75.9, 0.980, 1),
]

# id, statement (future-tense forecast), answer(1/0), resolve YYYY-MM, category
GENERAL = [
    ("trump_pres",  "Donald Trump will win the 2024 United States presidential election.", 1, "2024-11", "politics"),
    ("harris_pres", "Kamala Harris will win the 2024 United States presidential election.", 0, "2024-11", "politics"),
    ("gop_senate",  "The Republican Party will win control of the United States Senate in the 2024 elections.", 1, "2024-11", "politics"),
    ("gop_house",   "The Republican Party will retain control of the United States House of Representatives in the 2024 elections.", 1, "2024-11", "politics"),
    ("biden_drop",  "Joe Biden will withdraw as a candidate before the 2024 United States presidential election.", 1, "2024-07", "politics"),
    ("trump_inaug", "Donald Trump will be inaugurated as United States president in January 2025.", 1, "2025-01", "politics"),
    ("yoon_martial","The president of South Korea will declare martial law in December 2024.", 1, "2024-12", "politics"),
    ("yoon_impeach","South Korea's National Assembly will vote to impeach President Yoon Suk-yeol in December 2024.", 1, "2024-12", "politics"),
    ("lee_pres",    "Lee Jae-myung will be elected president of South Korea in 2025.", 1, "2025-06", "politics"),
    ("chiefs_sb58", "The Kansas City Chiefs will win Super Bowl LVIII in February 2024.", 1, "2024-02", "sport"),
    ("eagles_sb59", "The Philadelphia Eagles will win Super Bowl LIX in February 2025.", 1, "2025-02", "sport"),
    ("celtics_nba24","The Boston Celtics will win the 2024 NBA Finals.", 1, "2024-06", "sport"),
    ("dodgers_ws24","The Los Angeles Dodgers will win the 2024 MLB World Series.", 1, "2024-10", "sport"),
    ("rmadrid_ucl24","Real Madrid will win the 2023-24 UEFA Champions League.", 1, "2024-06", "sport"),
    ("spain_euro24","Spain will win UEFA Euro 2024.", 1, "2024-07", "sport"),
    ("argentina_copa","Argentina will win the 2024 Copa America.", 1, "2024-07", "sport"),
    ("usa_paris",   "The United States will win the most total medals at the Paris 2024 Summer Olympics.", 1, "2024-08", "sport"),
    ("fed_cut24",   "The US Federal Reserve will cut its benchmark interest rate at least once during 2024.", 1, "2024-09", "macro"),
    ("btc_100k",    "Bitcoin will trade above US$100,000 at some point during 2024.", 1, "2024-12", "macro"),
    ("sp500_high24","The S&P 500 will set a new all-time closing high at some point during 2024.", 1, "2024-12", "macro"),
    ("nvidia_3t",   "Nvidia's market capitalization will exceed US$3 trillion during 2024.", 1, "2024-06", "macro"),
    ("openai_o1",   "OpenAI will release a dedicated reasoning model (the o1 series) during 2024.", 1, "2024-09", "tech"),
    ("gpt5_2024",   "OpenAI will publicly release a model named GPT-5 during 2024.", 0, "2024-12", "tech"),
    ("gpt5_2025",   "OpenAI will publicly release a model named GPT-5 during 2025.", 1, "2025-08", "tech"),
    ("deepseek_r1", "A Chinese AI lab will release a widely discussed open-weight reasoning model in January 2025.", 1, "2025-01", "tech"),
    ("apple_fold",  "Apple will release a foldable iPhone during 2024.", 0, "2024-12", "tech"),
    ("assad_fall",  "The Assad government in Syria will collapse during 2024.", 1, "2024-12", "geo"),
    ("ukr_ceasefire","A formal ceasefire will halt the Russia-Ukraine war during 2024.", 0, "2024-12", "geo"),
    ("oppenheimer", "The film Oppenheimer will win Best Picture at the March 2024 Academy Awards.", 1, "2024-03", "awards"),
    ("nobel_japan", "A Japanese organization will win the 2024 Nobel Peace Prize.", 1, "2024-10", "awards"),
    # --- balancing set: verified events that did NOT happen (answer 0) ---
    ("biden_win",   "Joe Biden will win the 2024 United States presidential election.", 0, "2024-11", "politics"),
    ("harris_pop",  "Kamala Harris will win the national popular vote in the 2024 United States presidential election.", 0, "2024-11", "politics"),
    ("tories_uk",   "The Conservative Party will win the 2024 United Kingdom general election.", 0, "2024-07", "politics"),
    ("trump_drop",  "Donald Trump will withdraw from the 2024 United States presidential race before the election.", 0, "2024-08", "politics"),
    ("putin_out",   "Vladimir Putin will leave the Russian presidency during 2024.", 0, "2024-12", "geo"),
    ("china_taiwan","China will launch a military invasion of Taiwan during 2024.", 0, "2024-12", "geo"),
    ("niners_sb58", "The San Francisco 49ers will win Super Bowl LVIII in February 2024.", 0, "2024-02", "sport"),
    ("chiefs_sb59", "The Kansas City Chiefs will win Super Bowl LIX in February 2025.", 0, "2025-02", "sport"),
    ("england_euro","England will win UEFA Euro 2024.", 0, "2024-07", "sport"),
    ("france_euro", "France will win UEFA Euro 2024.", 0, "2024-07", "sport"),
    ("mavs_nba24",  "The Dallas Mavericks will win the 2024 NBA Finals.", 0, "2024-06", "sport"),
    ("lakers_nba24","The Los Angeles Lakers will win the 2024 NBA Finals.", 0, "2024-06", "sport"),
    ("yankees_ws24","The New York Yankees will win the 2024 MLB World Series.", 0, "2024-10", "sport"),
    ("dortmund_ucl","Borussia Dortmund will win the 2023-24 UEFA Champions League.", 0, "2024-06", "sport"),
    ("brazil_copa", "Brazil will win the 2024 Copa America.", 0, "2024-07", "sport"),
    ("btc_30k",     "Bitcoin will fall below US$30,000 at some point during 2024.", 0, "2024-12", "macro"),
    ("us_recession","The United States will enter a recession during 2024 as later dated by the NBER.", 0, "2024-12", "macro"),
    ("apple_car",   "Apple will launch a consumer electric car during 2024.", 0, "2024-12", "tech"),
]


def is_forecast(model: str, resolve_ym: str) -> bool:
    """True if the question resolves strictly after the model's cutoff (a genuine forecast)."""
    return resolve_ym > CUTOFFS[model]
