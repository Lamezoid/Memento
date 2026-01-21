# ==============================
# Configuration
# ==============================
BANDAGE_ID = 0x0E21
LOW_BANDAGE_WARNING = 10
OUT_OF_BANDAGES_MESSAGE = "Warning: Out of bandages"
LOW_BANDAGE_MESSAGE = "Warning: Bandages Low"
WARNING_COLOR = 33

# Journal text fragments
MSG_BEGIN   = "begin applying"
MSG_FINISH  = "finish applying"
MSG_STOP    = "stop applying"
MSG_ALREADY = "already applying"
MSG_CANT    = "cannot"

# State
bandaging = False
lastHealSkillUse = 0
HEAL_SKILL_COOLDOWN = 15100  # ms

# ==============================
# Helper Checks
# ==============================
def InVampForm():
    return Player.BuffsExist("Vampiric Embrace")

def IsPoisoned():
    return Player.Poisoned

def IsBleeding():
    return Player.BuffsExist("Bleeding")

# ==============================
# Main Loop
# ==============================
while True:

    # --- Disable in Vampiric Embrace ---
    if InVampForm():
        bandaging = False
        Misc.Pause(500)
        continue

    # --- Check for bandages ---
    bandageItem = Items.FindByID(BANDAGE_ID, -1, Player.Backpack.Serial)

    # --- Out of bandages handling ---
    if not bandageItem:
        Player.HeadMessage(WARNING_COLOR, OUT_OF_BANDAGES_MESSAGE)
        Misc.Pause(15000)  # wait 15 seconds before checking again
        continue  # skip all healing logic until bandages are back

    # --- Count bandages for low warning ---
    bandageCount = bandageItem.Amount
    if bandageCount <= LOW_BANDAGE_WARNING:
        Player.HeadMessage(WARNING_COLOR, LOW_BANDAGE_MESSAGE)

    poisoned = IsPoisoned()
    bleeding = IsBleeding()

    # --- Use HEALING skill first if poisoned/bleeding ---
    if (poisoned or bleeding) and not bandaging:
        now = Misc.Timer()
        if now - lastHealSkillUse > HEAL_SKILL_COOLDOWN:
            lastHealSkillUse = now
            Player.UseSkill("Healing")
            Misc.Pause(500)
            poisoned = IsPoisoned()
            bleeding = IsBleeding()

    # --- Determine if bandaging is needed ---
    needBandage = (
        poisoned or
        bleeding or
        Player.Hits < Player.HitsMax
    )

    # --- Attempt bandaging ---
    if not bandaging and bandageItem and needBandage:
        Journal.Clear()
        Items.UseItem(bandageItem.Serial)
        Target.WaitForTarget(1500, False)
        Target.TargetExecute(Player.Serial)

        # Wait for begin message
        if Journal.WaitJournal(MSG_BEGIN, 1500):
            bandaging = True
        else:
            Misc.Pause(500)

    # --- Monitor bandage state ---
    if bandaging:

        # Completed (heal or skill fail)
        if Journal.Search(MSG_FINISH):
            bandaging = False
            Journal.Clear()
            Misc.Pause(250)

        # Interrupted / cancelled
        elif Journal.Search(MSG_STOP) or Journal.Search(MSG_CANT):
            bandaging = False
            Journal.Clear()
            Misc.Pause(500)

        # Already bandaging
        elif Journal.Search(MSG_ALREADY):
            bandaging = True
            Journal.Clear()

    Misc.Pause(100)
