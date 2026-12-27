"""Transfer baseline. Fit heads only on source labels. No date or ID inputs."""
import numpy as np
from scipy.stats import rankdata
from scipy.special import ndtri
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression

def scale(train,test,mode='source'):
    def standard(a,ref):
        return ((a-ref.mean(0))/np.maximum(ref.std(0),1e-6)).clip(-5,5)
    def normal(a):
        return ndtri((rankdata(a,axis=0)-.5)/len(a)).clip(-4,4)
    if mode=='source':
        return standard(train,train),standard(test,train)
    if mode=='z':
        return standard(train,train),standard(test,test)
    if mode=='rank':
        return normal(train),normal(test)
    raise ValueError(mode)


def balanced(data,labels,test):
    m=LogisticRegression(class_weight='balanced',C=4./data.shape[1],max_iter=700,tol=2e-5)
    return m.fit(data,labels).predict_proba(test)


def forest(train,y,test,leaf=12):
    return ExtraTreesClassifier(n_estimators=280,max_features='sqrt',min_samples_leaf=leaf,
           random_state=351,class_weight='balanced',n_jobs=2).fit(train,y).predict_proba(test)


def scores(views,idx,y,target,mode,tree=True):
    norm={k:scale(x[idx],x[target],mode) for k,x in views.items()}
    stack=lambda names: [np.column_stack([norm[n][i] for n in names]) for i in range(2)]
    keys=list(norm)
    a,b=stack(keys)
    answer={}
    for name,(x,v) in norm.items():
        answer[name]=balanced(x,y,v)
    answer['views']=np.mean(list(answer.values()),axis=0)
    answer['joint']=balanced(a,y,b)
    if tree:
        answer['trees']=forest(a,y,b)
        answer['vote']=np.mean([answer[k] for k in ('joint','views','trees')],axis=0)
    return answer
