from game_executables import GameExecutables
from src.calculations.statistics import get_random_outcome

class GameStateOverride(GameExecutables):
    """
    This class is used to override or extend universal state.py functions for TBD 15625 Ways.
    """

    def reset_book(self):
        super().reset_book()

    def assign_special_sym_function(self):
        # We handle money symbol logic directly in gamestate/executables, 
        # but we could assign property handlers here if needed.
        pass

    def check_game_repeat(self):
        """Verify final simulation outcomes satisfied all distribution/criteria conditions."""
        if self.repeat is False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True
