"""Compare the analytic nested predictions to explicit train-only refits."""
import numpy as np
from model import factor, deleted, group_out, one_out


def check():
    rng = np.random.default_rng(775)
    x = rng.normal(size=(32, 7))
    y = np.arange(len(x)) % 4
    targets = np.eye(4)[y]
    k = np.exp(-.12 * np.square(x[:, None, :] - x[None, :, :]).sum(2))
    q, alpha = factor(k, y)
    views = {'first': k, 'second': k**2}
    pred, scores, gate = one_out(views, y)
    for i in (0, 5, 19, 31):
        analytic = deleted(q, alpha, targets, i)
        for j in range(len(x)):
            fit = np.setdiff1d(np.arange(len(x)), [i, j])
            a = k[np.ix_(fit, fit)] + .18 * np.eye(len(fit))
            direct = k[j, fit] @ np.linalg.solve(a, targets[fit])
            np.testing.assert_allclose(analytic[j], direct, atol=1.e-12)
        # The entire outer prediction is unchanged when the held truth changes.
        changed = y.copy()
        changed[i] = (changed[i] + 1) % 4
        train = np.delete(np.arange(len(x)), i)
        b, s, p = group_out(views, changed, train, np.array([i]))
        np.testing.assert_array_equal(b[0], pred[i])
        np.testing.assert_allclose(s[0], scores[i], atol=1e-7)
        np.testing.assert_allclose(p[0], gate[i], atol=1e-7)
    print("Nested deletions and end-to-end predictions match separate refits.")


if __name__ == '__main__':
    check()
