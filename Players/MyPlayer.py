from Player import Player
from Game import Action
import math


class MyPlayer(Player):
    # 1. Add your UINs seperated by a ':'
    #    DO NOT USE A COMMA ','
    #    We use CSV files and commas will cause trouble
    # 2. Write your strategy under the play function
    # 3. Add your team's name (this will be visible to your classmates on the leader board)

    UIN = "633008303"

    def __init__(self, error_rate):
        super().__init__(error_rate)
        self._reset_match_state()

    def _reset_match_state(self):
        self.round = 0
        self.my_history = []
        self.log_like_all_confess = 0.0
        self.log_like_all_silent = 0.0
        self.log_like_tft = 0.0
        self.last_probe_round = 0

    def _obs_logprob(self, observed_action, true_action):
        p = 1.0 - self.error_rate if observed_action == true_action else self.error_rate
        return math.log(max(p, 1e-9))

    def _update_models(self, observed_action):
        observed_round = self.round - 1

        self.log_like_all_confess += self._obs_logprob(observed_action, Action.Confess)
        self.log_like_all_silent += self._obs_logprob(observed_action, Action.Silent)

        if observed_round == 1:
            tft_true_action = Action.Silent
        else:
            tft_true_action = self.my_history[observed_round - 2]
        self.log_like_tft += self._obs_logprob(observed_action, tft_true_action)

    def _best_model(self):
        models = {
            "all_confess": self.log_like_all_confess,
            "all_silent": self.log_like_all_silent,
            "tft": self.log_like_tft,
        }
        ordered = sorted(models.items(), key=lambda item: item[1], reverse=True)
        best_name, best_score = ordered[0]
        second_score = ordered[1][1]
        confidence_gap = best_score - second_score
        return best_name, confidence_gap

    def play(self, opponent_prev_action):
        if opponent_prev_action == Action.Noop and self.round > 0:
            self._reset_match_state()

        self.round += 1

        if opponent_prev_action != Action.Noop:
            self._update_models(opponent_prev_action)

        if self.round == 1:
            action = Action.Silent
            self.my_history.append(action)
            return action

        best_model, confidence_gap = self._best_model()
        confident = confidence_gap >= 2.5

        if best_model == "all_confess" and confident:
            action = Action.Confess
            self.my_history.append(action)
            return action

        if best_model == "all_silent" and confident:
            action = Action.Confess
            self.my_history.append(action)
            return action

        if best_model == "tft" and confident:
            action = Action.Silent
            self.my_history.append(action)
            return action

        # Explore to separate "always silent" and "tit-for-tat".
        if self.round == 2 or (self.round > 10 and self.round - self.last_probe_round >= 25):
            action = Action.Confess
            self.last_probe_round = self.round
            self.my_history.append(action)
            return action

        action = Action.Silent
        self.my_history.append(action)
        return action

    def __str__(self):
        return "Noise Adaptive"
