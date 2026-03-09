import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

class GameConfig(Config):
    """Game specific configuration class for 15,625 Ways."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "tbd_15625_ways"
        self.provider_number = 0
        self.working_name = "TBD - 15,625 Ways"
        self.wincap = 5000
        self.win_type = "ways"
        self.rtp = 0.96
        self.construct_paths()

        # Game Dimensions
        self.num_reels = 5
        self.num_rows = [6] * self.num_reels
        
        # Board and Symbol Properties (from spec doc)
        self.paytable = {
            # Drill Machine
            (5, "H1"): 5.0,
            (4, "H1"): 2.0,
            (3, "H1"): 1.0,
            # Diamond Cluster
            (5, "H2"): 6.0,
            (4, "H2"): 3.0,
            (3, "H2"): 1.5,
            # Gold Cart
            (5, "H3"): 8.0,
            (4, "H3"): 4.0,
            (3, "H3"): 2.0,
            # Mid Symbols (Lantern, Helmet, Pickaxe, TNT Barrel)
            (5, "M1"): 2.0,
            (4, "M1"): 1.0,
            (3, "M1"): 0.5,
            (5, "M2"): 2.0,
            (4, "M2"): 1.0,
            (3, "M2"): 0.5,
            (5, "M3"): 2.0,
            (4, "M3"): 1.0,
            (3, "M3"): 0.5,
            (5, "M4"): 2.0,
            (4, "M4"): 1.0,
            (3, "M4"): 0.5,
            # Low Symbols (A, K, Q, J, 10)
            (5, "L1"): 1.0,
            (4, "L1"): 0.4,
            (3, "L1"): 0.2,
            (5, "L2"): 1.0,
            (4, "L2"): 0.4,
            (3, "L2"): 0.2,
            (5, "L3"): 1.0,
            (4, "L3"): 0.4,
            (3, "L3"): 0.2,
            (5, "L4"): 1.0,
            (4, "L4"): 0.4,
            (3, "L4"): 0.2,
            (5, "L5"): 1.0,
            (4, "L5"): 0.4,
            (3, "L5"): 0.2,
        }

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": [], "prize": ["P"]}

        self.freespin_triggers = {
            self.basegame_type: {3: 10, 4: 15, 5: 20},
            self.freegame_type: {3: 10, 4: 15, 5: 20},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 2}

        # Configurable Parameters (JSON payload equivalent)
        self.hold_spin_trigger = 6
        self.respins = 3
        self.jackpot_values = {
            "mini": 20.0,
            "minor": 50.0,
            "major": 200.0,
            "grand": 1000.0
        }
        self.money_symbol_weights = {
            # These values go directly into the reel strip weighting, translated to multi-values where applicable
            1.0: 400,
            2.0: 250,
            3.0: 150,
            5.0: 100,
            10.0: 60,
            20.0: 20,
            50.0: 5,
            # We handle Jackpots dynamically via events or assigning the numerical 'value' directly
            # but they represent 5 out of 1000 total weights for Jackpot
            "jackpot": 5 
        }

        self.features_trigger = {
            # Number of prize symbols to trigger superspin/hold&spin
            self.basegame_type: {self.hold_spin_trigger: "superspin"},
            self.freegame_type: {self.hold_spin_trigger: "superspin"},
        }
        
        # SuperSpin configuration 
        self.respin_count = self.respins

        # Reels
        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv", "SR0": "SR0.csv"}
        self.reels = {}
        # Ensure we have these for testing
        for r, f in reels.items():
            path = os.path.join(self.reels_path, f)
            if os.path.exists(path):
                self.reels[r] = self.read_reels_csv(path)
            else:
                self.reels[r] = [
                    ["H1", "M1", "L1", "S", "P", "W", "H2", "M2", "L2", "S", "P", "W"] * 10,
                    ["H1", "M1", "L1", "S", "P", "W", "H2", "M2", "L2", "S", "P", "W"] * 10,
                    ["H1", "M1", "L1", "S", "P", "W", "H2", "M2", "L2", "S", "P", "W"] * 10,
                    ["H1", "M1", "L1", "S", "P", "W", "H2", "M2", "L2", "S", "P", "W"] * 10,
                    ["H1", "M1", "L1", "S", "P", "W", "H2", "M2", "L2", "S", "P", "W"] * 10
                ]

        mode_maxwins = {"base": 5000, "bonus": 5000, "superspin_buy": 5000}

        self.bet_modes = [
            BetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=mode_maxwins["base"],
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    Distribution(
                        criteria="wincap",
                        quota=0.001,
                        win_criteria=mode_maxwins["base"],
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                                "superspin": {"SR0": 1},
                            },
                        },
                    ),
                    Distribution(
                        criteria="freegame",
                        quota=0.1,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                                "superspin": {"SR0": 1},
                            },
                        },
                    ),
                    Distribution(
                        criteria="superspin",
                        quota=0.08,  # Hold & Spin trigger distribution
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                                "superspin": {"SR0": 1},
                            },
                        },
                    ),
                    Distribution(
                        criteria="0",
                        quota=0.4,
                        win_criteria=0.0,
                        conditions={
                            "reel_weights": {self.basegame_type: {"BR0": 1}, "superspin": {"SR0": 1}},
                        },
                    ),
                    Distribution(
                        criteria="basegame",
                        quota=0.419,
                        conditions={
                            "reel_weights": {self.basegame_type: {"BR0": 1}, "superspin": {"SR0": 1}},
                        },
                    ),
                ],
            ),
            BetMode(
                name="bonus",
                cost=80.0,
                rtp=self.rtp,
                max_win=mode_maxwins["bonus"],
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    Distribution(
                        criteria="freegame",
                        quota=1.0,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                                "superspin": {"SR0": 1},
                            },
                        },
                    ),
                ],
            ),
            BetMode( # Custom Buy Feature for Hold & Spin
                name="superspin_buy",
                cost=100.0,
                rtp=self.rtp,
                max_win=mode_maxwins["superspin_buy"],
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    Distribution(
                        criteria="superspin",
                        quota=1.0,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                                "superspin": {"SR0": 1},
                            },
                        },
                    ),
                ],
            ),
        ]
