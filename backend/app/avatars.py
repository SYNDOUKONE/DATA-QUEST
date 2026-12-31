from typing import Literal

AvatarStyle = Literal["funny", "serious", "silly"]
AvatarFace = Literal["smile", "neutral", "wink", "surprised", "sleepy", "cool"]
AvatarColor = Literal["violet", "blue", "green", "orange", "pink", "red", "cyan", "yellow", "slate"]
AvatarAccessory = Literal["none", "glasses", "hat", "headphones", "crown", "scarf", "backpack", "star"]

DEFAULT_AVATAR: dict[str, str] = {
    "style": "funny",
    "face": "smile",
    "color": "violet",
    "accessory": "none",
}


def default_avatar() -> dict[str, str]:
    return dict(DEFAULT_AVATAR)
