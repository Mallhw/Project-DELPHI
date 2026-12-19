import numpy as np, pandas as pd
def load():
    W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv').sort_values(['recording', 'start_s']).reset_index(drop=True)
    g = W.groupby('recording'); W['prev_type'] = g.type.shift(); W['prev_end'] = g.end_s.shift(); W['prev_start'] = g.start_s.shift()
    W['gap'] = W.start_s - W.prev_end; W['run_end'] = g.end_s.transform(lambda e: e.cummax().shift())   # latest end of any earlier whistle (overlap check)
    W['overlap'] = W.start_s < W.run_end
    C = pd.read_parquet('contour/labelled_contours.parquet')[['id', 'dur'] + [f'c{i}' for i in range(30)]]
    return W.merge(C, left_on='whistle_id', right_on='id', how='left')
