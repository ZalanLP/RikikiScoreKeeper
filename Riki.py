import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys


class RikiScorekeepperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Riki Scorekeeper")
        self.root.geometry("700x600")
        
        self.settings = None
        self.scores = {}
        self.rounds_played = 0
        
        self.show_setup_screen()
    
    def show_setup_screen(self):
        self.clear_window()
        
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        title = ttk.Label(main_frame, text="Riki Scorekeeper Setup", font=("Arial", 18, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Number of players
        ttk.Label(main_frame, text="Number of Players:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.player_count_var = tk.IntVar(value=4)
        player_count_spin = ttk.Spinbox(main_frame, from_=2, to=12, textvariable=self.player_count_var, width=10)
        player_count_spin.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Player names frame (scrollable)
        ttk.Label(main_frame, text="Player Names:").grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))
        
        names_container = ttk.Frame(main_frame)
        names_container.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        canvas = tk.Canvas(names_container, height=200, highlightthickness=0)
        scrollbar = ttk.Scrollbar(names_container, orient="vertical", command=canvas.yview)
        names_frame = ttk.Frame(canvas)

        names_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=names_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        names_container.grid_rowconfigure(0, weight=1)
        names_container.grid_columnconfigure(0, weight=1)

        self.player_name_entries = []
        for i in range(12):
            entry = ttk.Entry(names_frame, width=20)
            entry.insert(0, f"Player{i+1}")
            entry.grid(row=i, column=0, pady=2, sticky=tk.W)
            self.player_name_entries.append(entry)

        # Allow mousewheel scrolling on Windows
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        names_container.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Game length type
        ttk.Label(main_frame, text="Track Game By:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.length_type_var = tk.StringVar(value="rounds")
        ttk.Radiobutton(main_frame, text="Rounds", variable=self.length_type_var, value="rounds").grid(row=4, column=1, sticky=tk.W)
        ttk.Radiobutton(main_frame, text="Target Score", variable=self.length_type_var, value="score").grid(row=5, column=1, sticky=tk.W)
        
        # Game length value
        ttk.Label(main_frame, text="Length Value:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.length_value_var = tk.IntVar(value=10)
        length_spin = ttk.Spinbox(main_frame, from_=1, to=100, textvariable=self.length_value_var, width=10)
        length_spin.grid(row=6, column=1, sticky=tk.W, pady=5)
        
        # Two one-card rounds
        self.two_card_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="Play two one-card rounds", variable=self.two_card_var).grid(row=7, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Allow no-trump all dealt
        self.allow_no_trump_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(main_frame, text="Allow all cards to be dealt (no trump)", variable=self.allow_no_trump_var).grid(row=8, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Enforce dealer restriction
        self.enforce_restriction_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="Enforce dealer bet restriction", variable=self.enforce_restriction_var).grid(row=9, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Start button
        start_button = ttk.Button(main_frame, text="Start Game", command=self.start_game)
        start_button.grid(row=10, column=0, columnspan=2, pady=20)
    
    def start_game(self):
        player_count = self.player_count_var.get()
        players = [entry.get() for entry in self.player_name_entries[:player_count]]
        
        # Calculate max cards per player
        max_cards = 52 // player_count
        remainder = 52 % player_count
        
        # If no trump allowed checkbox is NOT checked and we have perfect division, reduce max by 1
        if not self.allow_no_trump_var.get() and remainder == 0:
            max_cards -= 1
        
        self.settings = {
            "players": players,
            "length_type": self.length_type_var.get(),
            "length_value": self.length_value_var.get(),
            "two_rounds_with_one_card": self.two_card_var.get(),
            "allow_no_trump_all_dealt": self.allow_no_trump_var.get(),
            "enforce_dealer_bet_restriction": self.enforce_restriction_var.get(),
            "max_cards_per_player": max_cards,
        }
        
        self.scores = {name: 0 for name in self.settings["players"]}
        self.rounds_played = 0
        self.next_card_count = 1
        self.dealer_index = None
        self.one_card_round_played = False
        self.ascending_phase = True
        
        self.show_scorekeeper_screen()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_scorekeeper_screen(self):
        self.clear_window()

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title
        title_text = f"Riki Scorekeeper - Round {self.rounds_played + 1}"
        title = ttk.Label(main_frame, text=title_text, font=("Arial", 16, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=10)

        # Left: controls / actions
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=1, column=0, sticky=(tk.N, tk.W), padx=(0, 10))

        # Right: persistent scoreboard
        right_frame = ttk.LabelFrame(main_frame, text="Current Scores", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.N, tk.E))

        for i, player in enumerate(self.settings["players"]):
            player_label = ttk.Label(right_frame, text=f"{player}: {self.scores[player]}", font=("Arial", 12))
            player_label.grid(row=i, column=0, sticky=tk.W, padx=5, pady=5)

        # Check if game is over
        if self.check_game_over():
            self.show_game_over()
            return

        # New round button (left)
        add_round_button = ttk.Button(left_frame, text="Next Round", command=self.show_round_input_screen)
        add_round_button.grid(row=0, column=0, pady=10, sticky=tk.W)

        # End game button (left)
        end_game_button = ttk.Button(left_frame, text="End Game", command=self.show_game_over)
        end_game_button.grid(row=1, column=0, pady=5, sticky=tk.W)
    
    def check_game_over(self):
        if self.settings["length_type"] == "score":
            for score in self.scores.values():
                if score >= self.settings["length_value"]:
                    return True
        # For "rounds" type, game is over when descending back to 1 and completed one-card round(s)
        # This is detected in submit_tricks and handled directly there
        return False
    
    def show_game_over(self):
        self.clear_window()
        
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Confetti celebration
        confetti_label = ttk.Label(main_frame, text="🎉 ✨ 🎊 ✨ 🎉", font=("Arial", 24))
        confetti_label.grid(row=0, column=0, columnspan=2, pady=5)
        
        title = ttk.Label(main_frame, text="Game Complete!", font=("Arial", 18, "bold"))
        title.grid(row=1, column=0, columnspan=2, pady=10)
        
        # Final scores
        scores_frame = ttk.LabelFrame(main_frame, text="Final Scores", padding="10")
        scores_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        sorted_scores = sorted(self.scores.items(), key=lambda x: x[1], reverse=True)
        for i, (player, score) in enumerate(sorted_scores):
            score_label = ttk.Label(scores_frame, text=f"{i+1}. {player}: {score}", font=("Arial", 12))
            score_label.grid(row=i, column=0, sticky=tk.W, padx=5, pady=5)
        
        # Winner
        top_score = sorted_scores[0][1]
        winners = [name for name, score in sorted_scores if score == top_score]
        
        if len(winners) == 1:
            winner_text = f"Winner: {winners[0]} with {top_score} points!"
        else:
            winner_text = f"Tie: {', '.join(winners)} with {top_score} points!"
        
        winner_label = ttk.Label(main_frame, text=winner_text, font=("Arial", 14, "bold"), foreground="green")
        winner_label.grid(row=3, column=0, columnspan=2, pady=20)
        
        # New game button
        new_game_button = ttk.Button(main_frame, text="New Game", command=self.show_setup_screen)
        new_game_button.grid(row=4, column=0, pady=10)
        
        exit_button = ttk.Button(main_frame, text="Exit", command=self.root.quit)
        exit_button.grid(row=4, column=1, pady=10)
    
    def show_round_input_screen(self):
        """First step: collect bets for the upcoming round."""
        self.clear_window()

        cards = self.next_card_count

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        title = ttk.Label(main_frame, text=f"Round {self.rounds_played + 1} - Bets", font=("Arial", 16, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=10)

        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=1, column=0, sticky=(tk.N, tk.W))

        right_frame = ttk.LabelFrame(main_frame, text="Current Scores", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.N, tk.E), padx=(10, 0))
        for i, player in enumerate(self.settings["players"]):
            score_label = ttk.Label(right_frame, text=f"{player}: {self.scores[player]}", font=("Arial", 12))
            score_label.grid(row=i, column=0, sticky=tk.W, padx=5, pady=2)

        ttk.Label(left_frame, text="Cards per Player:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Label(left_frame, text=str(cards), font=("Arial", 12)).grid(row=0, column=1, sticky=tk.W, pady=5)

        # Dealer
        ttk.Label(left_frame, text="Dealer:").grid(row=1, column=0, sticky=tk.W, pady=5)
        if self.dealer_index is None:
            self.dealer_var = tk.StringVar(value=self.settings["players"][0])
            dealer_combo = ttk.Combobox(
                left_frame,
                textvariable=self.dealer_var,
                values=self.settings["players"],
                state="readonly",
                width=15
            )
            dealer_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        else:
            dealer_name = self.settings["players"][self.dealer_index]
            ttk.Label(left_frame, text=dealer_name, font=("Arial", 12)).grid(row=1, column=1, sticky=tk.W, pady=5)

        # Bets entry
        ttk.Label(left_frame, text="Place Bets:", font=("Arial", 12, "bold")).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        canvas = tk.Canvas(left_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        self.bet_entries = {}
        for i, player in enumerate(self.settings["players"]):
            ttk.Label(scrollable_frame, text=player).grid(row=i, column=0, sticky=tk.W, padx=5, pady=3)
            bet_var = tk.IntVar(value=0)
            bet_entry = ttk.Spinbox(scrollable_frame, from_=0, to=cards, textvariable=bet_var, width=5)
            bet_entry.grid(row=i, column=1, sticky=tk.W, padx=5, pady=3)
            self.bet_entries[player] = bet_var

        canvas.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        scrollbar.grid(row=3, column=2, sticky=(tk.N, tk.S))

        submit_button = ttk.Button(left_frame, text="Submit Bets", command=self.submit_bets)
        submit_button.grid(row=4, column=0, columnspan=2, pady=10)

        back_button = ttk.Button(left_frame, text="Back", command=self.show_scorekeeper_screen)
        back_button.grid(row=5, column=0, columnspan=2)

    def submit_bets(self):
        cards = self.next_card_count
        bets = {player: int(var.get()) for player, var in self.bet_entries.items()}
        total_bets = sum(bets.values())
        expected = cards

        if self.dealer_index is None:
            dealer = self.dealer_var.get()
            self.dealer_index = self.settings["players"].index(dealer)

        dealer_name = self.settings["players"][self.dealer_index]
        dealer_bet = bets.get(dealer_name, 0)
        sum_other = total_bets - dealer_bet
        forbidden = expected - sum_other

        # Unified validation: total bets must NOT equal cards per player
        if total_bets == expected:
            messagebox.showerror("Invalid Bets", f"Dealer may not choose {forbidden}.")
            return

        self.current_round_bets = bets
        self.show_trick_entry_screen()

    def show_trick_entry_screen(self):
        """Second step: collect tricks and score the round."""
        self.clear_window()
        cards = self.next_card_count

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        title = ttk.Label(main_frame, text=f"Round {self.rounds_played + 1} - Tricks", font=("Arial", 16, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=10)

        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=1, column=0, sticky=(tk.N, tk.W))

        right_frame = ttk.LabelFrame(main_frame, text="Current Scores", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.N, tk.E), padx=(10, 0))
        for i, player in enumerate(self.settings["players"]):
            score_label = ttk.Label(right_frame, text=f"{player}: {self.scores[player]}", font=("Arial", 12))
            score_label.grid(row=i, column=0, sticky=tk.W, padx=5, pady=2)

        ttk.Label(left_frame, text="Cards per Player:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Label(left_frame, text=str(cards), font=("Arial", 12)).grid(row=0, column=1, sticky=tk.W, pady=5)

        # Show dealer
        ttk.Label(left_frame, text="Dealer:").grid(row=1, column=0, sticky=tk.W, pady=5)
        dealer_name = self.settings["players"][self.dealer_index]
        ttk.Label(left_frame, text=dealer_name, font=("Arial", 12)).grid(row=1, column=1, sticky=tk.W, pady=5)

        # Tricks entry
        ttk.Label(left_frame, text="Record Tricks:", font=("Arial", 12, "bold")).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        canvas = tk.Canvas(left_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        self.trick_entries = {}
        for i, player in enumerate(self.settings["players"]):
            ttk.Label(scrollable_frame, text=player).grid(row=i, column=0, sticky=tk.W, padx=5, pady=3)
            bet_amount = getattr(self, "current_round_bets", {}).get(player, 0)
            ttk.Label(scrollable_frame, text=f"Bet: {bet_amount}").grid(row=i, column=1, sticky=tk.W, padx=8, pady=3)
            trick_var = tk.IntVar(value=0)
            trick_entry = ttk.Spinbox(scrollable_frame, from_=0, to=cards, textvariable=trick_var, width=5)
            trick_entry.grid(row=i, column=2, sticky=tk.W, padx=5, pady=3)
            self.trick_entries[player] = trick_var

        canvas.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        scrollbar.grid(row=3, column=2, sticky=(tk.N, tk.S))

        submit_button = ttk.Button(left_frame, text="Submit Tricks", command=self.submit_tricks)
        submit_button.grid(row=4, column=0, columnspan=2, pady=10)

        back_button = ttk.Button(left_frame, text="Back", command=self.show_round_input_screen)
        back_button.grid(row=5, column=0, columnspan=2)

    def submit_tricks(self):
        cards = self.next_card_count
        tricks = {player: int(var.get()) for player, var in self.trick_entries.items()}
        total_tricks = sum(tricks.values())
        expected = cards

        if total_tricks != expected:
            messagebox.showerror("Invalid Round", f"Total tricks ({total_tricks}) must equal cards per player ({expected}).")
            return

        # Apply scores using stored bets
        bets = getattr(self, "current_round_bets", {})
        for player in self.settings["players"]:
            bet = int(bets.get(player, 0))
            trick = int(tricks.get(player, 0))
            if bet == trick:
                score = 10 + (2 * bet)
            else:
                score = -2 * abs(trick - bet)
            self.scores[player] += score

        self.rounds_played += 1

        # Handle double one-card round option (based on setup setting only)
        if self.settings.get("two_rounds_with_one_card") and cards == 1 and not self.one_card_round_played:
            # This is the first one-card round; play the second
            self.one_card_round_played = True
            self.dealer_index = (self.dealer_index + 1) % len(self.settings["players"])
            self.next_card_count = 1
            self.show_round_input_screen()
            return

        # Reset flag after second one-card round (or if not playing two rounds)
        self.one_card_round_played = False

        # For "rounds" track type, handle ascending/descending phase
        if self.settings["length_type"] == "rounds":
            max_cards = self.settings.get("max_cards_per_player", 26)
            
            if self.ascending_phase:
                if self.next_card_count < max_cards:
                    self.next_card_count += 1
                else:
                    # Reached max, now start descending
                    self.ascending_phase = False
                    self.next_card_count -= 1
            else:
                # Descending phase
                if self.next_card_count > 1:
                    self.next_card_count -= 1
                else:
                    # Finished at 1 card, game is over
                    self.dealer_index = (self.dealer_index + 1) % len(self.settings["players"])
                    self.show_game_over()
                    return
        else:
            # For "score" track type, just increment normally
            self.next_card_count += 1

        self.dealer_index = (self.dealer_index + 1) % len(self.settings["players"])
        self.show_scorekeeper_screen()


def main():
    root = tk.Tk()
    app = RikiScorekeepperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
