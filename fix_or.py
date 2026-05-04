import sys
sys.path.insert(0, 'engine')
from process_sprites import process, OR_RULES
from pathlib import Path
broly = Path("assets/ins/DS _ DSi - Dragon Ball Z_ Supersonic Warriors 2 - Fighters - Broly.png")
process(broly, "or", OR_RULES, target_size=96, idle_row=1, max_idle_frames=8)
print("Done.")
