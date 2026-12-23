"""What each pose is called on each system."""

# pose: (Windows file, short label)
POSES = {
    "normal": "01 Normal",
    "help": "02 Help",
    "working": "03 Working",
    "busy": "04 Busy",
    "precision": "05 Precision",
    "text": "06 Text",
    "handwriting": "07 Handwriting",
    "unavailable": "08 Unavailable",
    "vertical": "09 Vertical",
    "horizontal": "10 Horizontal",
    "diagonal1": "11 Diagonal 1",
    "diagonal2": "12 Diagonal 2",
    "move": "13 Move",
    "alternate": "14 Alternate",
    "link": "15 Link",
    "extra": "16 Extra",
}

# First name is the real file, the rest are links to it. The long hex names are what
# older toolkits ask for when they hash a cursor bitmap instead of using a name.
XCURSOR = {
    "normal": "default left_ptr arrow top_left_arrow context-menu",
    "help": "help question_arrow whats_this left_ptr_help dnd-ask gumby"
    " 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "working": "progress left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f"
    " 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599",
    "busy": "wait watch clock",
    "precision": "crosshair cross cross_reverse diamond_cross tcross plus cell color-picker target",
    "text": "text xterm ibeam vertical-text",
    "handwriting": "pencil draft",
    "unavailable": "not-allowed no-drop crossed_circle forbidden circle dnd-none dnd-no-drop X_cursor"
    " pirate 03b6e0fcb3499374a867c041f52298f0",
    "vertical": "ns-resize size_ver sb_v_double_arrow v_double_arrow double_arrow row-resize split_v"
    " n-resize s-resize top_side bottom_side sb_up_arrow sb_down_arrow size-ver"
    " 00008160000006810000408080010102 2870a09082c103050810ffdffffe0204",
    "horizontal": "ew-resize size_hor sb_h_double_arrow h_double_arrow col-resize split_h e-resize"
    " w-resize left_side right_side sb_left_arrow sb_right_arrow size-hor"
    " 028006030e0e7ebffc7f7070c0600140 14fef782d02440884392942c11205230",
    "diagonal1": "nwse-resize size_fdiag bd_double_arrow nw-resize se-resize top_left_corner"
    " bottom_right_corner size-fdiag ul_angle lr_angle c7088f0f3e6c8088236ef8e1e3e70000",
    "diagonal2": "nesw-resize size_bdiag fd_double_arrow ne-resize sw-resize top_right_corner"
    " bottom_left_corner size-bdiag ur_angle ll_angle fcf1c3c7cd4491d801f1e1c78f100000",
    "move": "move fleur all-scroll size_all grabbing closedhand dnd-move dnd-link"
    " 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f"
    " fcf21c00b30f7e3f83fe0dfd12e71cff",
    "alternate": "up_arrow up-arrow center_ptr right_ptr draft_large draft_small",
    "link": "pointer hand hand1 hand2 pointing_hand grab openhand e29285e634086352946a0e7090d73106"
    " 9d800788f1b08800ae810202380a0822",
    "extra": "alias copy link dnd-copy zoom-in zoom-out 1081e37283d90000800003c07f3ef6bf"
    " 6407b0e94181790501fd1e167b474872 640fb0e74195791501fd1ed57b41487f"
    " 3085a0e285430894940527032f8b26df a2a266d0498c3104214a47bd64ab0fc8"
    " b66166c04f8c3109214a4fbd64a50fc8",
}

CG = "com.apple.coregraphics."
CC = "com.apple.cursor."
MACOS = {
    "normal": [CG + "Arrow", CG + "ArrowCtx", CG + "ArrowS", CC + "24"],
    "help": [CC + "40"],
    "working": [CC + "14", CC + "15", CC + "16"],
    "busy": [CG + "Wait", CC + "4"],
    "precision": [CC + "7", CC + "8", CC + "20", CC + "41"],
    "text": [CG + "IBeam", CG + "IBeamXOR", CG + "IBeamS", CC + "26"],
    "unavailable": [CC + "3"],
    "vertical": [CC + n for n in ("21", "22", "23", "31", "32", "36")],
    "horizontal": [CC + n for n in ("17", "18", "19", "27", "28", "38")],
    "diagonal1": [CC + n for n in ("33", "34", "35")],
    "diagonal2": [CC + n for n in ("29", "30", "37")],
    "move": [CG + "Move", CC + "39", CC + "11", CC + "12"],
    "link": [CC + "13", CC + "2"],
    "extra": [CG + "Alias", CG + "Copy", CC + "5", CC + "42", CC + "43"],
}
