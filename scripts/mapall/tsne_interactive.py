import numpy as np, pandas as pd, plotly.graph_objects as go
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); Y = np.load(f'{C}/all162k_tsne.npy').round(2)
TY = {'SW_Luna': ('Luna', '#257de0'), 'SW_Neo': ('Neo', '#f47230'), 'SW_Nikita': ('Nikita', '#00b894'), 'NSW_1': ('NSW 1 (shared)', '#f2a600'), 'SW_Yosefa': ('Yosefa', '#ee7fac'),
      'SW_Nana': ('Nana', '#008a17'), 'SW_Dana': ('Dana', '#6a4ce2'), 'SW_Shy': ('Shy', '#ec4647'), 'NSW_2': ('NSW 2/3', '#8a8a8a'), 'NSW_3': ('NSW 2/3', '#8a8a8a')}
YR = {2019: '#b6d5f8', 2020: '#9dc8f7', 2021: '#b9c3cf', 2023: '#c9b8a6', 2024: '#d4bfd8'}   # muted backgrounds so labelled colours stay readable
fig = go.Figure()
for y, col in YR.items():
    for h in sorted(M[M.year == y].hydrophone.unique()):
        ix = np.where((M.year == y) & (M.hydrophone == h))[0]; m = M.iloc[ix]
        fig.add_trace(go.Scattergl(x=Y[ix, 0], y=Y[ix, 1], mode='markers', name=f'{y} · {h.replace("channel_", "ch")} ({len(ix):,})', legendgroup=f'y{y}', legendgrouptitle_text=None,
                                   marker=dict(size=2.5, color=col, opacity=.6), customdata=np.c_[m.id.str.split('@').str[0], m.id.str.split('@').str[1]],
                                   hovertemplate=f'<b>unlabelled {y}</b> · {h.replace("channel_", "ch")}<br>segment %{{customdata[0]}}<br>at %{{customdata[1]}} s<extra></extra>'))
done = set()
for t, (nm, col) in TY.items():
    ix = np.where(M.type.isin([k for k, v in TY.items() if v[0] == nm]))[0]
    if nm in done or not len(ix): continue
    done.add(nm); m = M.iloc[ix]
    fig.add_trace(go.Scattergl(x=Y[ix, 0], y=Y[ix, 1], mode='markers', name=f'{nm} ({len(ix):,})', marker=dict(size=4, color=col, opacity=.9, line=dict(width=0)),
                               customdata=np.c_[m.id, m.type], hovertemplate='<b>%{customdata[1]}</b> (expert label)<br>%{customdata[0]}<extra></extra>'))
fig.update_layout(title=dict(text='<b>Map of every whistle (161,979)</b><br><sup>Dolphin wav2vec2 (layer 4) → per-group standardised → PCA 50 → t-SNE. Coloured = expert-labelled 2019–20 whistles; pale = unlabelled detections by year. Click legend items to hide/show; double-click to isolate; drag to zoom.</sup>', x=0.01),
                  template='simple_white', width=1300, height=900, legend=dict(itemsizing='constant', title='click to toggle'), xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor='x'),
                  hoverlabel=dict(bgcolor='white'), margin=dict(l=10, r=10, t=90, b=30),
                  annotations=[dict(text='Nearby = similar; distances between far-apart islands are not meaningful. Data: OpenWhistle (Sumbre lab, CC BY 4.0).', x=0, y=-0.03, xref='paper', yref='paper', showarrow=False, font=dict(size=11, color='#666'))])
fig.write_html('share/tsne_all_interactive.html', include_plotlyjs=True); import os; print(round(os.path.getsize('share/tsne_all_interactive.html') / 1e6, 1), 'MB')
