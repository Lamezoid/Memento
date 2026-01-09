# modify for carrying weight
maxweight = 500

DIRECTION_MAP = {
    "north": "North",
    "south": "South",
    "east": "East",
    "west": "West",
    "northeast": "Right",
    "northwest": "Up",
    "southeast": "Down",
    "southwest": "Left"
}

def EmptyHands():
    weapon = Player.GetItemOnLayer("RightHand")
    if weapon:
        Items.Move(weapon, Player.Backpack.Serial, 0)
        Misc.Pause(1000)

    offhand = Player.GetItemOnLayer("LeftHand")
    if offhand:
        Items.Move(offhand, Player.Backpack.Serial, 0)
        Misc.Pause(1000)

def RunSteps(direction, steps=1, pause=500):
    if steps < 1:
        return

    dir_num = DIRECTION_MAP[direction.lower()]

    # Check if the player is already facing the desired direction
    if Player.Direction != dir_num:
        # first call turns the character without moving
        Player.Run(direction)
        Misc.Pause(pause)

    # Now move the remaining steps
    for _ in range(steps):
        Player.Run(direction)
        Misc.Pause(pause)

def DigHere(pause=1500):
    # Make sure our shovel didn't break... todo, add shovel crafting
    shovel = Player.GetItemOnLayer("RightHand") or Player.GetItemOnLayer("LeftHand")
    if not shovel:
        Misc.SendMessage("No shovel equipped!", 33)
        return

    if Player.Weight >= maxweight:
        return
    # Use the shovel
    Items.UseItem(shovel)
    if not Target.WaitForTarget(2000):
        Misc.SendMessage("No target cursor!", 33)
        return

    # Target the tile you're standing on
    Target.TargetExecute(Player.Position.X, Player.Position.Y, Player.Position.Z)
    
    Journal.Clear()
    while Journal.Search("There is no metal here to mine.") == False:
        Misc.Pause(500)
        
def WalkPerimeter(steps_per_side=5, loops=1, pause=500):
    directions = ["northeast", "northeast", "northeast", "northeast", "northeast",
                  "west", "west", "west", "west", "west", "west", "west", "west",
                  "northwest", "west", "west", "west", "west", "west", "west", 
                  "southwest", "southwest", "west", "west", "south", "southeast",
                  "east", "east", "east", "east", "east", "east", "east", "east",
                  "east", "south", "east", "east", "east", "south"]

    for _ in range(loops):
        for d in directions:
            DigHere(15000)
            RunSteps(d, steps_per_side, pause)
            

###############
# MAIN SCRIPT #
###############

SHOVEL_ID = 0x0F39
shovel = Items.FindByID(SHOVEL_ID, -1, Player.Backpack.Serial)

# Add auto shovel crafting later
if not shovel:
    Misc.SendMessage("I'm out of shovels.", 33)
    raise SystemExit

# Recall to mine
Items.UseItem(0x419440A4)
Gumps.WaitForGump(0x5f026c76, 10000)
Gumps.SendAction(0x5f026c76, 414)
Misc.Pause(3000)
    
EmptyHands()

# Equip shovel
Player.EquipItem(shovel)
Misc.Pause(1000)

WalkPerimeter(5,1,500)

# Empty hands and re-equip LRC item
EmptyHands()
Player.EquipItem(0x41E4778E)