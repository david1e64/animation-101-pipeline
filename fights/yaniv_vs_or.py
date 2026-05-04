from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "engine"))

from fight import Beat, FightScript

script = FightScript([
    Beat(time=1.0,  actor="yaniv", action="walk"),
    Beat(time=2.0,  actor="or",    action="walk"),
    Beat(time=3.0,  actor="yaniv", action="attack", target="or", damage=15),
    Beat(time=3.2,  actor="or",    action="hit"),
    Beat(time=4.5,  actor="or",    action="attack", target="yaniv", damage=12),
    Beat(time=4.7,  actor="yaniv", action="hit"),
    Beat(time=6.0,  actor="yaniv", action="special", target="or", damage=25),  # depth_charge
    Beat(time=6.3,  actor="or",    action="hit"),
    Beat(time=8.0,  actor="or",    action="special", target="yaniv", damage=20),  # binding_verdict
    Beat(time=8.3,  actor="yaniv", action="hit"),
    Beat(time=10.0, actor="yaniv", action="special", target="or", damage=30),  # underwater_mine
    Beat(time=10.5, actor="or",    action="death"),
    Beat(time=12.0, actor="yaniv", action="victory"),
])
