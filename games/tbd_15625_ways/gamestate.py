from game_override import GameStateOverride
from game_events import win_info_prize_event, new_sticky_event, reveal_prize_event
from src.events.events import reveal_event, update_freespin_event, set_win_event, set_total_event

class GameState(GameStateOverride):
    """Handle all game-logic and event updates for 15625 Ways."""

    def run_spin(self, sim, simulation_seed=None):
        """Entry point for all game-modes."""
        self.reset_seed(sim, simulation_seed)
        self.repeat = True
        
        while self.repeat:
            self.reset_book()
            
            # Handling Buy Features
            if self.betmode == "superspin_buy":
                # Ensure we trigger superspin right away
                self.run_superspin()
            elif self.betmode == "bonus":
                self.gametype = self.config.freegame_type
                self.tot_fs = self.config.freespin_triggers[self.gametype].get(3, 10) # default to 10
                self.run_freespin()
            else:
                self.draw_board(emit_event=True)

                self.evaluate_ways_board()
                self.win_manager.update_gametype_wins(self.gametype)
                
                # Check for triggering Hold & Spin (Superspin)
                money_symbols = self.extract_money_values()
                if len(money_symbols) >= self.config.hold_spin_trigger:
                    self.run_superspin_from_base(money_symbols)
                # Or Check Scatter condition and trigger freegame
                elif self.check_fs_condition() and self.check_freespin_entry():
                    self.run_freespin_from_base()

                self.evaluate_finalwin()
            
            self.check_repeat()

        self.imprint_wins()

    def run_freespin(self):
        """Standard Free Spins cycle"""
        self.reset_fs_spin()
        self.hold_spin_multiplier = 1 # multiplier grows by +1 after each respin in Hold & Spin during FS
        
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=True)

            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
            
            # Check retrigger
            if self.check_fs_condition():
                self.update_fs_retrigger_amt()

            # Check Hold & Spin inside Free Spins
            money_symbols = self.extract_money_values()
            if len(money_symbols) >= self.config.hold_spin_trigger:
                self.run_superspin_from_base(money_symbols) # The multiplier will automatically apply

        self.end_freespin()

    def run_superspin_from_base(self, triggering_money_symbols: list):
        """Setup initial state for hold & spin transition from base/free game"""
        self.existing_sticky_symbols = []
        self.sticky_symbols = []
        
        # Populate initial trigger symbols
        for sym_pos in triggering_money_symbols:
            # Re-evaluate money value to get actual assigned value rather than dummy 'P'
            prize_data = self.assign_money_value()
            sym_details = {
                "reel": sym_pos["reel"],
                "row": sym_pos["row"],
                "prize_data": prize_data,
                "value": prize_data["value"]
            }
            self.sticky_symbols.append(sym_details)
            self.existing_sticky_symbols.append((sym_pos["reel"], sym_pos["row"]))
            
        # Broadcast initial sticky trigger event if required
        # For simplicity, we just flow into superspin directly
        self.run_superspin(is_transition=True)

    def run_superspin(self, is_transition=False):
        """Hold & Spin mode."""
        
        if not is_transition:
            # If bought directly or forced
            self.repeat = False
            self.reset_superspin()
            self.existing_sticky_symbols = []
            self.sticky_symbols = []
            
            # Ensure we have minimum triggering symbols (simulate them landing)
            # In a real scenario, you'd want to draw a board that naturally has 6 symbols
            # But since this is a math model, we can force-create sticky symbols if bought
            # For brevity, let's just trigger loop until we have at least 6
            while len(self.existing_sticky_symbols) < self.config.hold_spin_trigger:
                self.create_board_reelstrips()
                new_stickys = self.check_for_new_prize()
        else:
            # Transitioned from base or free game
            # We already have self.sticky_symbols populated
            self.gametype = "superspin" 
            self.fs = 0 # reset respin counter
            self.tot_fs = self.config.respins # set total respins to 3
        
        while self.fs < self.tot_fs:
            self.update_freespin() # Use same incrementer
            self.create_board_reelstrips() # Draw from SR0
            
            self.replace_board_with_stickys()
            reveal_prize_event(self)

            new_sticky_symbols = self.check_for_new_prize()
            
            if len(new_sticky_symbols) > 0:
                new_sticky_event(self, new_sticky_symbols)
                # Any new Money symbol resets respins to 3
                self.fs = 0 
                # Multiplier grows by +1 after each respin in Hold & Spin during FS
                if self.gametype == self.config.freegame_type:
                    self.hold_spin_multiplier += 1
                update_freespin_event(self)

        # End of respins, tally wins
        prize_win = self.get_final_board_prize()
        self.win_data = prize_win
        
        if prize_win["totalWin"] > 0:
            self.win_manager.update_spinwin(prize_win["totalWin"])
            self.win_manager.update_gametype_wins(self.gametype)

        if self.win_manager.spin_win > 0:
            win_info_prize_event(self)
            self.evaluate_wincap()
            set_win_event(self)
            
        set_total_event(self)
        
        # If it was a forced buy, we evaluate final win here
        # If transition, we return to the calling function (run_spin or run_freespin) which handles final win
        if not is_transition:
            self.evaluate_finalwin()
        else:
            # revert gametype back to original (basegame or freegame)
            if self.betmode == "bonus":
               self.gametype = self.config.freegame_type
            else:
               self.gametype = self.config.basegame_type 

