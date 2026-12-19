import numpy as np, time
from openTSNE import TSNE
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; Z = np.load(f'{C}/all162k_pca50_corrected.npy'); t = time.time()
Y = TSNE(perplexity=50, n_jobs=8, random_state=0, verbose=False).fit(Z); np.save(f'{C}/all162k_tsne.npy', np.asarray(Y, np.float32)); print('tsne done', round(time.time() - t), 's')
