"""Compare frozen audio summaries, a small predictive encoder and their combination."""
import copy
import json
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, log_loss
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(2)
torch.manual_seed(122)
rng = np.random.default_rng(122)
folder = Path('raw/spectra')
items = json.loads((folder / 'items.json').read_text())
frames = [np.fromfile(folder / (str(row['file'])+'.bin'), dtype='<f4').reshape(-1, 29) for row in items]
y = np.array([row['label'] for row in items])
dates = np.array([row['day'] for row in items])
days, counts = np.unique(dates, return_counts=True)
# Hold out whole calendar dates in chronological order. Cut at the nearest
# whole-day boundary to 60% and 80%, using counts only.
def boundary(fraction):
    return np.argmin(np.abs(np.cumsum(counts)/len(y)-fraction)) + 1

i, j = boundary(.6), boundary(.8)
assert 0 < i < j < len(days)
train, val, test = [np.flatnonzero(np.isin(dates, group)) for group in (days[:i], days[i:j], days[j:])]
print('Split', [(len(g), sorted(set(dates[g].tolist()))) for g in (train,val,test)])
for ids in (train,val,test):
    assert len(ids) >= 40 and y[ids].mean() == .5
assert len({r['file'] for r in items}) == len(y)
assert all(f[:,28].sum() >= 1 for f in frames)
active = [f[f[:,28]>0,:28] for f in frames]

# Tiny JEPA-style experiment. Neighbors predict the representation of a
# hidden center frame 30 ms away. Never concatenate unrelated clips.
def windows(f):
    mask = f[6:-6,28]>0
    return np.stack([f[:-12,:28],f[6:-6,:28],f[12:,:28]],axis=1)[mask]

scaler = StandardScaler().fit(np.concatenate([active[k] for k in train]))
w = np.concatenate([windows(frames[k]) for k in train])
windows_in = torch.tensor((w-scaler.mean_)/scaler.scale_, dtype=torch.float32)
encoder = nn.Sequential(nn.Linear(28,40),nn.ReLU(),nn.Linear(40,20),nn.ReLU())
target = copy.deepcopy(encoder).requires_grad_(False)
predictor = nn.Sequential(nn.Linear(40,48), nn.ReLU(), nn.Linear(48,20))
opt = torch.optim.AdamW([*encoder.parameters(),*predictor.parameters()],lr=.002)
for step in range(1250):
    a,b,c = windows_in[torch.randint(len(w),(256,))].unbind(1)
    z = torch.cat([encoder(a),encoder(c)],dim=1)
    pred = predictor(z)
    with torch.no_grad():
        goal = F.layer_norm(target(b),(20,))
    # Encourage variable dimensions instead of learning a constant vector.
    loss = F.smooth_l1_loss(pred,goal) + .25*F.relu(.6-z.std(dim=0)).mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
    with torch.no_grad():
        for t,p in zip(target.parameters(),encoder.parameters()):
            t.lerp_(p,.01)
print('Unlabeled triplets', len(w), 'loss', float(loss.detach()))

def summary(x):
    change = np.abs(np.diff(x,axis=0)).mean(0) if len(x)>1 else np.zeros(x.shape[1])
    return np.concatenate([x.mean(0),x.std(0),change])

with torch.no_grad():
    raw = np.stack([summary(f.astype(float)) for f in active])
    latent = np.stack([summary(encoder(torch.tensor(scaler.transform(f),dtype=torch.float32)).numpy().astype(float)) for f in active])
heads, validation, predictions = [], [], []
for name, data in [('spectrum',raw),('predictive',latent),('combined',np.hstack([raw,latent]))]:
    scale = StandardScaler().fit(data[train])
    x = scale.transform(data)
    if name == 'spectrum':
        ref_space = x
    trials = []
    for C in (.001,.01,.1,1.0):
        lr = LogisticRegression(C=C,max_iter=2000).fit(x[train],y[train])
        trials.append((balanced_accuracy_score(y[val],lr.predict(x[val])),
                       -log_loss(y[val],lr.predict_proba(x[val])),C,lr))
    score, _, C, lr = max(trials)
    logits = lr.decision_function(x)
    temp = min([.5,.75,1,1.5,2,3,4],key=lambda t: log_loss(y[val],1/(1+np.exp(-logits[val]/t))))
    p = 1/(1+np.exp(-logits/temp))
    validation.append((float(score),-log_loss(y[val],p[val])))
    heads.append(dict(type=name,mean=scale.mean_,scale=scale.scale_,w=lr.coef_[0],b=lr.intercept_[0],
                      temperature=temp,C=C,validation=score))
    predictions.append(p)

winner = max(range(3), key=lambda k: validation[k])
print('Locked winner', heads[winner]['type'], validation)
for head,p in zip(heads,predictions):
    head['matrix'] = confusion_matrix(y[test],p[test]>.5).tolist()
    head['test'] = balanced_accuracy_score(y[test],p[test]>.5)
    head['brier'] = np.mean((p[test]-y[test])**2)
    print('RESULT', head['type'], head['C'], head['validation'], head['test'], head['matrix'], head['brier'])

# Training-set exemplars near class-specific cluster centers. The test
# gallery is sampled independently of predictions and includes mistakes.
refs = []
for label in [0,1]:
    ids = train[y[train]==label]
    centers = KMeans(n_clusters=4,n_init=10,random_state=83).fit(ref_space[ids]).cluster_centers_
    for center in centers:
        refs.append(min((k for k in ids if k not in refs),key=lambda k: np.linalg.norm(ref_space[k]-center)))
dist = np.sqrt(np.mean((ref_space[:,None]-ref_space[refs])**2,axis=2)).min(axis=1)
limit = np.quantile(dist[val],.99)
examples = [k for pair in zip(*(rng.choice(test[y[test]==l],4,replace=False) for l in (0,1))) for k in pair]
rng.shuffle(examples)
print('Gallery predictions', [(int(k),int(y[k]),round(float(predictions[winner][k]),3),round(float(dist[k]),2)) for k in examples], 'cutoff', limit)
with open('dist/colony.pcm','wb') as out:
    def pack(k,reference):
        item = items[k].copy()
        data = np.fromfile('raw/colony/'+str(item['file'])+'.pcm',dtype='<i2')
        start = item['start32']
        item['offset'] = out.tell()//2
        data[start:start+item['length']].tofile(out)
        if reference:
            item['vector'] = ref_space[k]
        else:
            item['expected'] = [p[k] for p in predictions]
        return item
    references = [pack(k,True) for k in refs]
    gallery = [pack(k,False) for k in examples]

def simplify(x):
    if isinstance(x,np.ndarray):return x.round(8).tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))

model = dict(mean=scaler.mean_,scale=scaler.scale_,
             encoder=[dict(w=l.weight.detach().numpy().astype(float),b=l.bias.detach().numpy().astype(float))
                      for l in encoder if isinstance(l,nn.Linear)],
             heads=heads,winner=winner,limit=limit,references=references,examples=gallery,
             splits=[dict(n=len(ids),days=sorted(set(dates[ids].tolist()))) for ids in (train,val,test)])
Path('dist/colony.json').write_text(json.dumps(model,default=simplify,allow_nan=False,separators=(',',':'))+'\n')
# Full audit trail. Each row carries source file, day and three model scores.
with open('data/context-test.csv','w') as out:
    print('file,date,caller,context,spectrum_sleep,predictive_sleep,combined_sleep',file=out)
    for k in test:
        print(items[k]['file'],dates[k],items[k]['caller'],[3,12][y[k]],*[round(float(p[k]),7) for p in predictions],sep=',',file=out)
