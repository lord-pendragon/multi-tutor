import time
from main import API_KEY
from LLMs.output_evaluator import OutputEvaluator
from dataclasses import dataclass, field
from statistics import median, mean

@dataclass
class Turn:
    role: str              
    text: str
    ts: float                 
    aligned: bool | None = None                    
    verdict:  str  | None = None                                     
    engaged: bool | None = None                    
    emotion: str | None = None
    confidence: int | None = None
    exp_T: int | None = None
    delta_t: int | None = None


V_AVG      = 20                            
MIN_MULT   = 0.5                                          
MAX_MULT   = 4.0                                          

@dataclass
class Conversation:
    turns: list[Turn] = field(default_factory=list)

                                                                              
    def add(self, role: str, text: str, ts: float | None = None):
        ts = ts or time.time()
        self.turns.append(Turn(role, text, ts))

                                                                          
        if role == "user" and len(self.turns) >= 2 and self.turns[-2].role == "bot":
            self._explain_last_gap()

                                                                             
        if role == "bot":
            self._evaluate_alignment_for_last_bot()
            self._log_metrics_snapshot()

    def as_dict_list(self) -> list[dict]:
        """Return every turn in a JSON-serialisable shape."""
        out = []
        for idx, t in enumerate(self.turns, start=1):
            out.append({
                "turn":      idx,
                "role":      t.role,
                "text":      t.text,
                "ts":        t.ts,
                "aligned":   t.aligned,
                "verdict":   t.verdict,
                "engaged":   t.engaged,
                "emotion":   t.emotion,
                "confidence": t.confidence
            })
        return out


    def _explain_last_gap(self):
        bot, user = self.turns[-2], self.turns[-1]
        T = len(bot.text) / V_AVG
        lower = T * MIN_MULT
        upper = T * MAX_MULT
        delta = user.ts - bot.ts

        user.engaged = lower <= delta <= upper
        user.exp_T   = round(T, 2)                          
        user.delta_t = round(delta, 2)

        state = "ENGAGED" if user.engaged else "DISENGAGED"
        print(f"[ENGAGE] {state} | resp={len(bot.text)} "
            f"Texp={T:.1f}s  userΔ={delta:.1f}s")


        
    def _evaluate_alignment_for_last_bot(self):
        idx = len(self.turns) - 1
        bot_turn = self.turns[idx]
        if bot_turn.aligned is not None:                          
            return

        from LLMs.output_evaluator import OutputEvaluator
        from main import API_KEY
        oe = OutputEvaluator(api_key=API_KEY)

        user_txt = self.turns[idx - 1].text
        verdict  = oe.evaluate_response(bot_turn.text, user_txt)
        bot_turn.verdict  = verdict
        bot_turn.aligned  = verdict.startswith("Acceptable")

                                 
        status = "✓ OK" if bot_turn.aligned else "✗ BAD"
        rar_now = self.response_alignment_rate()                        
        print(f"[ALIGN] {status} | {verdict} | RAR {rar_now:.2%}")

    metrics_log: list[dict] = field(default_factory=list)

    def _log_metrics_snapshot(self):
        bot_turn = self.turns[-1]                                          
        usr = self.turns[-2] if len(self.turns) >= 2 else None
        rar = self.response_alignment_rate()
        utr = self.user_transition_rate()

        self.metrics_log.append({
            "turn"      : len(self.turns),
            "RAR"       : rar,
            "UTR"       : utr,
            "confidence": bot_turn.confidence,
            "emotion"   : bot_turn.emotion,
            "aligned"   : bot_turn.aligned,
            "verdict"   : bot_turn.verdict,
            "engaged"   : getattr(usr, "engaged", None),                
            "expT"      : getattr(usr, "exp_T" , None),
            "delta"     : getattr(usr, "delta_t", None)
        })





                                                                             
                                                                             
                                                                             
    def user_transition_rate(self) -> float:
        """
        UTR =  (# transitions flagged disengaged) / (# transitions evaluated)
            We start evaluating only after the first 2 bot→user gaps.
        """


                                                                            
                                                                       
                                                                            
        pairs = [
            (self.turns[i], self.turns[i + 1])
            for i in range(len(self.turns) - 1)
            if self.turns[i].role == "bot" and self.turns[i + 1].role == "user"
        ]

                                                                 
                           
                                                                                  
                        

                                                                            
                                         
                                                                            
        disengaged = 0
        for bot, user in pairs:
            T        = len(bot.text) / V_AVG                                 
            lower    = T * MIN_MULT                         
            upper    = T * MAX_MULT                        
            delta    = user.ts - bot.ts                               

            if delta < lower or delta > upper:
                disengaged += 1

        total = len(pairs)
        return disengaged / total if total > 0 else 0.0                                  


                                                                             
                                                                             
                                                                             
    def response_alignment_rate(self) -> float:
        aligned = total = 0

        for idx, turn in enumerate(self.turns):
            if turn.role != "bot":
                continue
            aligned += bool(turn.aligned)                   
            total   += 1
        return aligned / total if total > 0 else 0.0


