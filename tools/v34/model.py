"""Nested, exact leave-one-recording-out acoustic stacking.

Each base view fits kernel ridge regression against four one-hot targets.
The inverse of a principal submatrix gives the exact deleted-fit predictions.
Only the combiner sees the resulting out-of-fold scores, never metadata.
"""
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from sklearn.linear_model import LogisticRegression

ARMS = ('timbre','flat','hierarchy','fusion')


def factor(k, y):
    a = k.copy()
    a.flat[::len(a)+1] += .18
    q = cho_solve(cho_factor(a,check_finite=False),np.eye(len(y)),check_finite=False)
    return q, q @ np.eye(4)[y]


def deleted(q, alpha, targets, i):
    # Inside outer fold i, each row j must be predicted by a model that
    # has seen neither i nor j. The diagonal of the Schur complement
    # provides the leave-j-out correction for every j in a single pass.
    col = q[i]
    weight = col/col[i]
    denom = q.diagonal() - weight*col
    denom[i] = 1.
    inner = targets - (alpha - weight[:,None]*alpha[i])/denom[:,None]
    inner[i] = targets[i] - alpha[i]/col[i]
    return inner


def combine(train, y, test):
    def head(x, target, xs):
        return LogisticRegression(C=.4, class_weight='balanced', solver='newton-cholesky', max_iter=50,
                                  tol=1e-6).fit(x*3, target).predict_proba(xs*3)
    # Fixed comparison chosen before observing scores. Balanced binary
    # sleep odds have an implicit 1:1 prior. Convert to 1:3 for 4-way BA.
    flat = head(train,y,test)
    p = head(train,(y==3).astype(int),test)[:,1]
    other = y!=3
    sub = head(train[other],y[other],test)
    h = np.where(p>=.5,3,sub.argmax(1))
    ps = p/(3-2*p)
    soft = np.column_stack((sub*(1-ps[:,None]),ps))
    fused = (flat+soft)/2
    return np.column_stack((test[:,:4].argmax(1),flat.argmax(1),h,fused.argmax(1))), fused, p


def one_out(kernel, y, workers=1):
    from joblib import Parallel, delayed
    targets = np.eye(4)[y]
    fits = [factor(k,y) for k in kernel.values()]
    def predict(i):
        x = np.column_stack([deleted(q,alpha,targets,i) for q,alpha in fits])
        tr = np.arange(len(y))!=i
        out, scores, p = combine(x[tr], y[tr], x[i:i+1])
        return out[0],scores[0],p[0]
    rows = Parallel(n_jobs=workers, batch_size=12)(
        delayed(predict)(i) for i in range(len(y)))
    return tuple(np.stack(v) for v in zip(*rows))


def group_out(kernel, y, train, test):
    a,b=[],[]
    for k in kernel.values():
        q,alpha=factor(k[np.ix_(train,train)],y[train])
        a.append(np.eye(4)[y[train]] - alpha/q.diagonal()[:,None])
        b.append(k[np.ix_(test,train)]@alpha)
    return combine(np.column_stack(a),y[train],np.column_stack(b))
