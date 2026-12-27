"""Replay the fusion comparison after the boundary correction, keeping the chosen model fixed."""
from sequence import (BASE, PAIRS, persistent, lda, lag, density, np, softmax, metrics, predict)
from report import save_table


def frame(x,a,mode):
    if mode=='simple':
        p=lag(x,a,3,300,.7)
        h=lag(x,a,8,7200,.7)
        l=lag(x,a,24,21600,.9)
        parts=[x,p,h,l,np.abs(x-p),np.abs(x-h)]
    else:
        p=lag(x,a,4,60,.7)
        h=lag(x,a)
        l=lag(x,a,24,14400,.95)
        parts=[x,p,h,l,np.abs(x-p),np.abs(x-h),np.abs(x-l)]
        if mode=='equal':
            p=lag(x,a,4,None,1)
            l=lag(x,a,24,None,1)
            parts=[x,p,l,np.abs(x-p),np.abs(x-l)]
        if mode=='minimal':parts=[x,h,np.abs(x-h)]
        if mode=='scale':parts=[x,p,h,l]
    return np.column_stack(parts+[density(a)])


def projection(a,b):
    from sequence import stacked,z,eigh
    x,t=stacked(a),stacked(b)
    gram=x.T@lag(x,a,1,None)/len(x)
    cov=x.T@x/len(x)
    v=eigh((gram+gram.T)/2,cov+20*np.eye(cov.shape[0]))[1][:,::-1][:,:12]
    return z(x@v),z(t@v)


def grid(g):
    a,b=[dict(np.load(BASE/f'features{k}.npz')) for k in [PAIRS[g],g]]
    y=np.load(BASE/f'truth{PAIRS[g]}.npz')['y']
    order=dict(np.load(BASE/'order'/f'order-{g}.npz'))
    x,t=projection(a,b)
    out={}
    for mode in ('simple','full','scale','minimal','equal'):
        for k in (4,6,8,12):
            name=mode+str(k)
            p=lda(frame(x[:,:k],a,mode),y,frame(t[:,:k],b,mode))
            out[name]=p
            for label,q in [('base',order['v35_pair']),('mask',order['combined'])]:
                for w in (1/3,.5):
                    out[name+label+str(round(w,2))]=softmax(
                        (1-w)*np.log(p.clip(1e-30))+w*np.log(q.clip(1e-30)),axis=1)
    assert np.array_equal(out['minimal4mask0.33'].argmax(1),
                          np.load(BASE/f'scores{g}.npz')['full'].argmax(1))
    return out


def tabulate(pairs):
    rows=[]
    for key in pairs[16]:
        row=dict(setting=key)
        for g in (16,17):
            pred=pairs[g][key]
            y=np.load(BASE/f'truth{g}.npz')['y']
            m=metrics(y,pred.argmax(1))
            for field in ('ba','sleep_tp','sleep_fp'):
                row[f'{field}_{g}']=m[field]
            for label,r in zip(['feeding','protest','perch','sleep'],m['recall']):
                row[f'{label}_{g}']=r
        row['mean_ba']=(row['ba_16']+row['ba_17'])/2
        rows.append(row)
    return sorted(rows,key=lambda r:-r['mean_ba'])

if __name__=='__main__':
    import sys
    use_transformer='--transformer' in sys.argv
    if use_transformer:
        data={g:dict(np.load(BASE/f'transformer{g}.npz')) for g in (16,17)}
    else:
        data={g:grid(g) for g in (16,17)}
    rows=tabulate(data)
    name='transformer' if use_transformer else 'screen'
    save_table(BASE/f'{name}.csv',rows)
    for row in rows[:4]:
        print(row['setting'],*[round(100*row[k],2) for k in ['mean_ba','ba_16','ba_17']])
