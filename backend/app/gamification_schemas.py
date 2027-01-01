from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class LevelInfo(BaseModel):
    level: int
    name: str
    current_xp: int
    next_level_xp: int | None
    progress_rate: float


class BadgeRead(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    icon: str
    awarded: bool
    awarded_at: datetime | None


class GamificationSummary(BaseModel):
    total_xp: int
    level: LevelInfo
    current_streak: int
    longest_streak: int
    hearts: int
    gems: int
    is_listed: bool
    timezone: str
    badges: list[BadgeRead]


class ChallengeRead(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    xp_reward: int
    gems_reward: int
    claimed: bool


class ChallengeClaimResult(BaseModel):
    challenge_id: int
    claimed: bool
    xp_awarded: int
    gems_awarded: int
    total_xp: int
    total_gems: int


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    username: str
    avatar: dict
    total_xp: int


class LeaderboardResponse(BaseModel):
    period: str
    entries: list[LeaderboardEntry]


class TimezoneUpdate(BaseModel):
    timezone: str


class PrivacyUpdate(BaseModel):
    is_listed: bool


class HeartRecoveryResult(BaseModel):
    hearts: int
    gems: int
    recovered: bool


class FriendRead(BaseModel):
    id: int
    username: str
    avatar: dict
    status: Literal["pending", "accepted"]
    direction: Literal["incoming", "outgoing", "accepted"]
    added: bool
