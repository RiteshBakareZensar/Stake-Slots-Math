"""Main file for generating results for TBD 15625 Ways game."""
import sys
import os

# Add root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from gamestate import GameState
from game_config import GameConfig
from utils.rgs_verification import execute_all_tests
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":

    num_threads = 5
    rust_threads = 10
    batching_size = 50000
    compression = True
    profiling = False

    # Simulate 100k spins for precision
    num_sim_args = {
        "base": int(1e5),
        "bonus": int(1e4),
        "superspin_buy": int(1e4)
    }

    run_conditions = {
        "run_sims": True,
        "run_optimization": False, # Skipped for now
        "run_analysis": False,
        "run_format_checks": True,
    }
    
    target_modes = ["base", "bonus", "superspin_buy"]

    config = GameConfig()
    gamestate = GameState(config)

    if run_conditions["run_sims"]:
        create_books(
            gamestate,
            config,
            num_sim_args,
            batching_size,
            num_threads,
            compression,
            profiling,
        )

    generate_configs(gamestate)

    if run_conditions["run_format_checks"]:
        execute_all_tests(config)
