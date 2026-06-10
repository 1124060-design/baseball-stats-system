from dataclasses import dataclass, field
from typing import List
from datetime import datetime
from enum import Enum

# ===== 事件列舉 =====
class PlayEvent(Enum):
    """比賽事件類型"""
    STRIKE = "strike"           # 好球
    BALL = "ball"               # 壞球
    HIT = "hit"                 # 安打
    OUT = "out"                 # 出局
    BB = "walk"                 # 四壞
    HBP = "hit_by_pitch"        # 死球
    SACK = "sacrifice"          # 犧牲打
    RUN = "run"                 # 得分
    ER = "earned_run"           # 自責分

# ===== 投手統計類 =====
@dataclass
class PitcherStats:
    """投手統計"""
    name: str
    total_pitches: int = 0       # 總投球數
    strikes: int = 0             # 好球數
    outs_recorded: int = 0       # 記錄出局數（0-2）
    earned_runs: int = 0         # 自責分
    strikeouts: int = 0          # 三振數
    
    @property
    def strike_percentage(self) -> float:
        """好球率"""
        if self.total_pitches == 0:
            return 0.0
        return (self.strikes / self.total_pitches) * 100
    
    @property
    def innings_pitched(self) -> float:
        """投球局數（浮點數表示）"""
        # 例：5 out + 1 out = 5.1 局 → 5 + 1/3
        full_innings = self.outs_recorded // 3
        remaining_outs = self.outs_recorded % 3
        return full_innings + (remaining_outs / 3)
    
    @property
    def era(self) -> float:
        """防禦率 (ERA)"""
        if self.innings_pitched == 0:
            return 0.0
        return (self.earned_runs / self.innings_pitched) * 9
    
    @property
    def k9(self) -> float:
        """每9局三振數"""
        if self.innings_pitched == 0:
            return 0.0
        return (self.strikeouts / self.innings_pitched) * 9
    
    def record_pitch(self, is_strike: bool):
        """紀錄一球"""
        self.total_pitches += 1
        if is_strike:
            self.strikes += 1
    
    def record_out(self):
        """紀錄出局"""
        self.outs_recorded += 1
    
    def record_earned_run(self):
        """紀錄自責分"""
        self.earned_runs += 1
    
    def record_strikeout(self):
        """紀錄三振"""
        self.strikeouts += 1

# ===== 打者統計類 =====
@dataclass
class BatterStats:
    """打者統計"""
    name: str
    hits: int = 0                # 安打數
    at_bats: int = 0             # 打數
    plate_appearances: int = 0   # 打席
    walks: int = 0               # 四壞
    hit_by_pitch: int = 0        # 死球
    sacrifice: int = 0           # 犧牲打
    runs: int = 0                # 得分
    
    @property
    def batting_average(self) -> float:
        """打擊率"""
        if self.at_bats == 0:
            return 0.0
        return self.hits / self.at_bats
    
    @property
    def on_base_percentage(self) -> float:
        """上壘率 (OBP)"""
        # (H + BB + HBP) / (AB + BB + HBP + SF)
        numerator = self.hits + self.walks + self.hit_by_pitch
        denominator = self.at_bats + self.walks + self.hit_by_pitch + self.sacrifice
        if denominator == 0:
            return 0.0
        return numerator / denominator
    
    def record_hit(self):
        """紀錄安打"""
        self.hits += 1
        self.at_bats += 1
        self.plate_appearances += 1
    
    def record_out(self):
        """紀錄出局"""
        self.at_bats += 1
        self.plate_appearances += 1
    
    def record_walk(self):
        """紀錄四壞（打席+1，但AB不變）"""
        self.walks += 1
        self.plate_appearances += 1
    
    def record_hbp(self):
        """紀錄死球"""
        self.hit_by_pitch += 1
        self.plate_appearances += 1
    
    def record_sacrifice(self):
        """紀錄犧牲打（PA+1，AB不變）"""
        self.sacrifice += 1
        self.plate_appearances += 1
    
    def record_run(self):
        """紀錄得分"""
        self.runs += 1

# ===== 比賽紀錄類 =====
@dataclass
class GameRecord:
    """比賽紀錄"""
    date: datetime
    home_team: str
    away_team: str
    location: str
    weather: str = ""
    pitchers: List[PitterStats] = field(default_factory=list)
    batters: List[BatterStats] = field(default_factory=list)
    
    def add_pitcher(self, pitcher: PitcherStats):
        """新增投手"""
        self.pitchers.append(pitcher)
    
    def add_batter(self, batter: BatterStats):
        """新增打者"""
        self.batters.append(batter)
    
    def get_summary(self) -> dict:
        """產出賽後報告摘要"""
        return {
            "date": self.date.isoformat(),
            "matchup": f"{self.away_team} @ {self.home_team}",
            "location": self.location,
            "weather": self.weather,
            "pitching_leaders": [
                {
                    "name": p.name,
                    "era": round(p.era, 2),
                    "strike_pct": round(p.strike_percentage, 1),
                    "k9": round(p.k9, 2)
                }
                for p in self.pitchers
            ],
            "batting_leaders": [
                {
                    "name": b.name,
                    "avg": f".{int(round(b.batting_average * 1000)):03d}",
                    "obp": f".{int(round(b.on_base_percentage * 1000)):03d}"
                }
                for b in self.batters
            ]
        }

# ===== 使用示例 =====
if __name__ == "__main__":
    # 建立比賽紀錄
    game = GameRecord(
        date=datetime.now(),
        home_team="台北啤酒",
        away_team="台中啤酒",
        location="天母球場",
        weather="晴"
    )
    
    # 新增投手
    pitcher = PitcherStats(name="王小明")
    game.add_pitcher(pitcher)
    
    # 模擬比賽事件
    pitcher.record_pitch(is_strike=True)   # 好球
    pitcher.record_pitch(is_strike=False)  # 壞球
    pitcher.record_pitch(is_strike=True)   # 好球
    pitcher.record_out()                   # 出局
    pitcher.record_earned_run()            # 自責分
    
    # 新增打者
    batter = BatterStats(name="李大衛")
    game.add_batter(batter)
    
    # 模擬打者事件
    batter.record_hit()       # 安打
    batter.record_walk()      # 四壞
    batter.record_hit()       # 安打
    
    # 即時統計
    print(f"投手 {pitcher.name} ERA: {pitcher.era:.2f}")
    print(f"投手 {pitcher.name} 好球率: {pitcher.strike_percentage:.1f}%")
    print(f"打者 {batter.name} 打擊率: .{int(round(batter.batting_average * 1000)):03d}")
    print(f"打者 {batter.name} 上壘率: .{int(round(batter.on_base_percentage * 1000)):03d}")
    
    # 賽後報告
    print("\n=== 賽後報告 ===")
    print(game.get_summary())
