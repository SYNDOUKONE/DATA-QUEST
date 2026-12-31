from typing import Literal

AvatarStyle = Literal["funny", "serious", "silly"]
AvatarColor = Literal["violet", "blue", "green", "orange", "pink"]
AvatarAccessory = Literal["none", "glasses", "hat", "headphones"]

DEFAULT_AVATAR: dict[str, str] = {
    "style": "funny",
    "color": "violet",
    "accessory": "none",
}


def default_avatar() -> dict[str, str]:
    return dict(DEFAULT_AVATAR)
