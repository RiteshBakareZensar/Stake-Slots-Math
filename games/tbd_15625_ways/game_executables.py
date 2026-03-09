import random
from copy import deepcopy
from game_calculations import GameCalculations
from src.calculations.ways import Ways

class GameExecutables(GameCalculations):
    """Executables specific to tbd_15625_ways"""

    def evaluate_ways_board(self, mult=1):
        """Standard ways evaluation with an optional multiplier"""
        self.win_data = Ways.get_ways_data(self.config, self.board, mult)
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)

    def extract_money_values(self):
        """
        Check for 6+ 'P' symbols. Extract values dynamically.
        """
        money_positions = []
        for reel, _ in enumerate(self.board):
            for row, sym in enumerate(self.board[reel]):
                if sym.name == "P":
                    money_positions.append({"reel": reel, "row": row})
        return money_positions

    def assign_money_value(self):
        """
        Roll a prize value based on config weights. 
        In free spins, the minimum value is 2x. 
        """
        weights = self.config.money_symbol_weights
        
        # Adjust weights for free spins (minimum 2x)
        if self.gametype == self.config.freegame_type:
            # Shift the 1x weight into 2x
            shifted_weights = deepcopy(weights)
            shifted_weights[2.0] += shifted_weights[1.0]
            del shifted_weights[1.0]
            weights = shifted_weights
            
        choices = list(weights.keys())
        probs = list(weights.values())
        
        chosen_val = random.choices(choices, weights=probs, k=1)[0]
        
        if chosen_val == "jackpot":
            # Select which jackpot randomly or based on defined secondary weights 
            # For simplicity let's use equal weight since it's an aggregated tier in config
            jp_tiers = list(self.config.jackpot_values.keys())
            chosen_jp = random.choice(jp_tiers)
            return {"type": "jackpot", "name": chosen_jp, "value": self.config.jackpot_values[chosen_jp]}
        else:
            return {"type": "multiplier", "value": float(chosen_val)}

    # Hold & Spin Specific
    def check_for_new_prize(self) -> list:
        """Check for prizes landing on most recent reveal."""
        new_sticky_symbols = []
        for reel, _ in enumerate(self.board):
            for row, sym in enumerate(self.board[reel]):
                if sym.name == "P" and (reel, row) not in self.existing_sticky_symbols:
                    prize_data = self.assign_money_value()
                    sym_details = {
                        "reel": reel,
                        "row": row,
                        "prize_data": prize_data,
                        "value": prize_data["value"]
                    }
                    new_sticky_symbols.append(sym_details)
                    self.sticky_symbols.append(deepcopy(sym_details))
                    self.existing_sticky_symbols.append((reel, row))

        return new_sticky_symbols

    def replace_board_with_stickys(self) -> None:
        """Replace board with sticky symbols."""
        for sym in self.sticky_symbols:
            self.board[sym["reel"]][sym["row"]] = self.create_symbol("P")
            # We don't have standard prize attribute injection here, so we keep track via sticky_symbols

    def get_final_board_prize(self) -> dict:
        """Get final board win."""
        total_win = 0.0
        winning_pos = []
        
        # In free spins, Hol & Spin multiplier grows
        fs_mult = self.hold_spin_multiplier if self.gametype == self.config.freegame_type else 1
        
        is_grand = len(self.sticky_symbols) == (self.config.num_reels * self.config.num_rows[0])

        if is_grand:
            total_win += self.config.jackpot_values["grand"] * fs_mult
            winning_pos.append({"type": "jackpot", "name": "grand", "value": self.config.jackpot_values["grand"] * fs_mult})

        for sym in self.sticky_symbols:
            val = sym["value"] * fs_mult
            total_win += val
            winning_pos.append(
                {"reel": sym["reel"], "row": sym["row"], "value": val, "prize_data": sym["prize_data"]},
            )

        return_data = {"totalWin": total_win, "wins": winning_pos}
        return return_data
