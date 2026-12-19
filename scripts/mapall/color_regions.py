import numpy as np, pandas as pd, plotly.graph_objects as go, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); Y = np.load(f'{C}/all162k_tsne.npy').round(2)
M['isl'] = pd.read_parquet(f'{C}/all162k_islands.parquet').isl.to_numpy(); S = pd.read_csv('mapall/islands.csv', index_col=0)
KIND = [  # (name, colour, regions, plain-language note) — order = legend order, most interesting first
 ('Whistle bouts: repeated identical whistles (likely signature whistles)', '#f47230', [7, 12, 13, 19], 'Same whistle repeated 4–10× in one event; mostly 2021'),
 ('Known dolphins (2019–20 labelled territory)', '#257de0', [20, 22, 24], 'Where the expert-labelled Luna, Neo, Nikita etc. sit'),
 ('Single whistles, 2021–23', '#00b894', [1, 2, 3, 4, 5, 6, 9, 10, 18], 'One faint whistle per event; often with the 20 kHz hum'),
 ('Noisy 2023 recordings (mostly hydrophone ch1)', '#6a4ce2', [21, 23, 25, 26, 29, 30], 'Whistles buried in shrimp snaps and banded hum'),
 ('Whistles hit by loud bursts / overload', '#ec4647', [11, 16], 'Broadband blocks over the whistle'),
 ('Fragments / probable false detections', '#bdbdbd', [8, 14, 15, 17, 27, 28], 'Single 0.4 s windows, lowest detector confidence')]
kind_of = {r: k for k, (_, _, rs, _) in enumerate(KIND) for r in rs}; M['kind'] = M.isl.map(kind_of); assert M.kind.notna().all()
cent = M.assign(x=Y[:, 0], y=Y[:, 1]).groupby('isl')[['x', 'y']].median()
summary = M.groupby('kind').size(); print({KIND[k][0][:40]: f'{n:,} ({n / len(M):.0%})' for k, n in summary.items()})
# ---- interactive
fig = go.Figure(); yrs = np.where(M.year > 0, M.year.astype(str) + ' ' + M.hydrophone.str.replace('channel_', 'ch'), 'labelled ' + M.type.fillna('').str.replace('SW_', ''))
for k, (nm, col, rs, note) in list(enumerate(KIND))[::-1]:     # draw grey first, orange last (on top)
    ix = np.where(M.kind == k)[0]
    fig.add_trace(go.Scattergl(x=Y[ix, 0], y=Y[ix, 1], mode='markers', name=f'{nm} · {len(ix):,}', marker=dict(size=2.5 if k else 3.2, color=col, opacity=.55 if k == 5 else .75),
        customdata=np.c_[M.isl.to_numpy()[ix], yrs[ix]], hovertemplate=f'<b>region %{{customdata[0]}}</b> · {nm.split(":")[0].split(" (")[0]}<br>%{{customdata[1]}}<br><i>{note}</i><extra></extra>'))
TY = {'SW_Luna': ('Luna', '#0e3d7e'), 'SW_Neo': ('Neo', '#9b3c0c'), 'SW_Nikita': ('Nikita', '#006c55'), 'SW_Nana': ('Nana', '#006c10'), 'SW_Yosefa': ('Yosefa', '#b0336a'), 'SW_Dana': ('Dana', '#3d2a99'), 'SW_Shy': ('Shy', '#a3191a'), 'NSW_1': ('NSW 1', '#8a5e00')}
for t, (nm, col) in TY.items():
    ix = np.where(M.type == t)[0]
    fig.add_trace(go.Scattergl(x=Y[ix, 0], y=Y[ix, 1], mode='markers', name=f'expert label: {nm} · {len(ix):,}', visible='legendonly', legendgroup='lab', marker=dict(size=4, color=col),
        hovertemplate=f'<b>{nm}</b> (expert label)<extra></extra>'))
ann = [dict(x=cent.x[r], y=cent.y[r], text=f'<b>{r}</b>', showarrow=False, font=dict(size=11, color='#191919'), bgcolor='rgba(255,255,255,.85)', bordercolor=KIND[kind_of[r]][1], borderwidth=2, borderpad=2) for r in cent.index]
fig.update_layout(title=dict(text='<b>Map of every whistle (161,979), coloured by what each region contains</b><br><sup>Orange = the interesting part: bouts of repeated identical whistles. Numbers = regions (see examples sheet). Expert-labelled dolphins are hidden layers: click them in the legend to show. Drag to zoom; double-click to reset.</sup>', x=0.01),
                  template='simple_white', width=1400, height=950, legend=dict(itemsizing='constant', x=1.0, y=1, font=dict(size=11)), xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor='x'),
                  hoverlabel=dict(bgcolor='white'), margin=dict(l=10, r=10, t=90, b=30), annotations=ann + [dict(text='Region kinds were assigned from each region\'s statistics and an example spectrogram; boundaries are approximate. Data: OpenWhistle (Sumbre lab, CC BY 4.0).', x=0, y=-0.03, xref='paper', yref='paper', showarrow=False, font=dict(size=11, color='#666'))])
fig.write_html('/Users/matt/Worker/data/delphi-models/maps/whistle_map_coloured.html', include_plotlyjs=True)
# ---- static
fig2, a = plt.subplots(figsize=(14, 10), facecolor='white')
for k, (nm, col, rs, note) in list(enumerate(KIND))[::-1]:
    ix = np.where(M.kind == k)[0]; a.scatter(Y[ix, 0], Y[ix, 1], s=.6 if k else 1.0, c=col, lw=0, alpha=.5 if k == 5 else .7, rasterized=True, label=f'{nm} ({len(ix):,})')
for r in cent.index: a.text(cent.x[r], cent.y[r], str(r), fontsize=9, weight='bold', ha='center', va='center', bbox=dict(boxstyle='circle,pad=0.2', fc='white', ec=KIND[kind_of[r]][1], lw=1.8))
h, l = a.get_legend_handles_labels(); a.legend(h[::-1], l[::-1], loc='upper left', bbox_to_anchor=(0, -0.01), ncol=2, markerscale=12, frameon=False, fontsize=10)
a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
a.set_title('Map of every whistle (161,979), coloured by what each region contains', loc='left', fontsize=15, weight='bold')
fig2.savefig('share/whistle_map_coloured.png', dpi=110, bbox_inches='tight'); print('ok')
