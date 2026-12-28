"""Follow the same selected feeding example through the v42 score updates."""
import json,numpy as np
from scipy.special import softmax
from pathlib import Path
from example42 import example

def main():
    ix,base=example()
    p={g:dict(np.load(f'bench42/probs{g}.npz')) for g in [1,2]}
    for g in p:np.testing.assert_array_equal(p[g]['ids'],base[g]['ids'])
    scores={}
    for k in ('F','S','K','P','J'):
        scores[k]=softmax(np.log([p[g][k][i] for g,i in ix]).mean(0))
    np.testing.assert_allclose(scores['F'],json.load(open('data/v42/example.json'))['scores']['F'])
    np.testing.assert_allclose(scores['J'],softmax(sum(np.log(scores[k]) for k in ['S','K','P'])-2*np.log(scores['F'])))
    rel={k:(scores[k]/scores['F']) for k in ['S','K','P']}
    display={k:(v/v[3]).tolist() for k,v in rel.items()}
    record={'n':len(ix),'scores':{k:v.tolist() for k,v in scores.items()},
            'factors_relative_to_sleep':display}
    f=Path('data/v42/extension.json')
    f.write_text(json.dumps(record,indent=2)+'\n')
    print(f.read_text())
if __name__=='__main__':main()
