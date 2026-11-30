"""Run every experiment in dependency-safe order."""
from . import b3_unit_balls,b4_high_dim,c3_transforms,d3_hilbert,e3_avalanche,f4_hill,g2_involutions

def main():
    """Run all Lab 02 experiments in a fixed order."""
    for module in (b3_unit_balls,b4_high_dim,c3_transforms,d3_hilbert,e3_avalanche,f4_hill,g2_involutions): module.run()

if __name__=='__main__': main()
