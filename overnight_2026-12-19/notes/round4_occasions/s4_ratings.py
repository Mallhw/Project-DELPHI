"""Ratings as read from the sheets, entered before any key was opened."""
import pandas as pd,os
H=os.path.dirname(os.path.abspath(__file__))
h=("2 2 2 0 0 1 2 2 2|2 0 2 2 0 0 0 0 2|2 2 1 2 2 2 0 0 0|2 2 2 2 0 2 0 2 2|0 0 0 0 2 2 2 1 1|2 2 0 0 0 2 0 1 1|0 0 1 0 2 0 0 0 2|"
"2 2 0 2 2 2 0 2 1|1 2 2 0 0 0 0 2 2|2 0 2 2 2 2 2 0 2|2 1 2 2 0 2 2 0 0|2 2 2 2 2 2 2 2 2|0 1 2 0 0 2 2 1 2|0 1 0 1 1 0 0 0 0|2 2 0 0 2 0 0 1 2|0 2 2 0 2 2 2 1 1|0 0 1 0 2 2 0 0 2|2 2 0 2 0 0 0")
r="2 2 2 2 1 0 0 2 2|2 2 0 1 2 0 2 1 0|2 2 0 1 0 0 0 1 0|2 2 1 2 0 2 2 1 0|2 0 2 2 1 0 2 2 2|2 0 0 2 2 0 2 2 2"
l=("U 1 0 0 1 P P F F|0 U P F 0 P P 0 0|F F 0 0 0 0 F 0 F|F 1 F 0 F 0 0 0 0|F 0 0 P 1 0 F P F|F 0 0 0 U F 0 F 0|0 0 0 1 P P P P 0|0 F 0 F F F 1 0 0|0 1 0 0 F 0 0 0 F|"
"F F 1 P F P P F 1|F 1 U U P 0 1 0 0|P 1 F 0 F U 0 0 0|F F 0 P F 1 0 F 0|1 1 0 F 0 0 U 0 0|0 0 F F F 0 P 0 0|P 0 0 F P 0 U F F|0 P P 0 F P 0 F 0|0 U F F 0 F F 0 0|F 0 F 0 P 0 U P 0|1 F U 0 0 F P F 0|"
"P 0 F 0 F P F 0 0|U 0 0 F F 0 U 0 0|0 0 1 0 P 0 0 0 1|U 0 P F 0 F 0 P 0|F U P 0 F 0 0 F P|F 0 P 0 0 F 0 P 0|0 P 0 U 0 F 0 0 F|F P F P 1")
for n,s,k in (('H',h,160),('R',r,54),('L',l,248)):
    v=s.replace('|',' ').split();assert len(v)==k,(n,len(v));pd.DataFrame(dict(id=range(k),rating=v)).to_csv(H+f'/ratings_{n}.csv',index=False)
