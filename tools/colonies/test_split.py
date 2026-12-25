"""Fast leakage checks without any audio or third-party packages."""
import unittest
from design import check_split, select, CONTEXTS, SPLITS

class ProtocolTest(unittest.TestCase):
    def test_rosters(self):
        for group in SPLITS.values():
            for source,dest in group:
                check_split(source,dest)
        # Members of group 16 lived in 9 and 10, even when their IDs
        # are absent from the call subset we happen to use.
        for source,dest in [((9,),16),((10,17),16),((16,),9),((17,),17)]:
            with self.assertRaises(AssertionError):
                check_split(source,dest)

    def test_audio_and_participants(self):
        train = [dict(group=16,caller=211,other=216,digest=c,code=c) for c in CONTEXTS]
        test = [dict(group=17,caller=215,other=210,digest=c+100,code=c) for c in CONTEXTS]
        bg = [dict(group=16,caller=-211,other=-208,digest=500)]
        def sample():
            return select(train+test,bg,(16,),17)
        self.assertEqual(sample(),(train,test,bg))
        for row,key,value in [(train[0],'other',215),(bg[0],'caller',-215),
                              (test[0],'digest',train[0]['digest']),(test[0],'digest',500)]:
            orig = row[key]
            row[key] = value
            with self.assertRaises(AssertionError):
                sample()
            row[key] = orig

if __name__=='__main__':
    unittest.main()
