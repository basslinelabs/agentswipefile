"""Refresh the approved share card from the current authored brand composition."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
shutil.copyfile(ROOT/'branding/brand-kit/social/open-graph-1200x630.png',ROOT/'static/images/social-masthead-v1.png')
print('Current brand share image copied: 1200 x 630.')
