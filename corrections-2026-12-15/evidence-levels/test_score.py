import unittest, json, score as S
B=dict(entrant="X",dim="E",claim="c",result="positive",public_data=True,matched_control=True,ci_excludes_zero=True,replicated=True,external_tasks=True,unaffiliated_live_repro=False,system_generated=True,source="u")
class T(unittest.TestCase):
    def test_ladder(self):
        for lv,k in {4:{},5:dict(unaffiliated_live_repro=True),3:dict(external_tasks=False),2:dict(matched_control=False),1:dict(result="null")}.items(): self.assertEqual(S.level({**B,**k}),lv)
    def test_hand_written_successor_capped(self): self.assertEqual(S.level({**B,"system_generated":False}),2)
    def test_unpublished_is_assertion(self): self.assertEqual(S.level({**B,"public_data":False}),1)
    def test_weak_positive_cannot_hide_strong_null(self): self.assertEqual(S.score([{**B,"matched_control":False},{**B,"claim":"n","result":"null"}])["X"]["E"]["level"],1)
    def test_self_assigned_level_rejected(self): self.assertRaises(ValueError,S.score,[{**B,"level":5}])
    def test_rank_refuses_self_scoring(self):
        r=[dict(entrant="X",protocol_id="p",scored_by="X",score=9),dict(entrant="Y",protocol_id="p",scored_by="lab",score=1)]; self.assertIn("UNRANKED",S.rank(r,"p")); r[0]["scored_by"]="lab"; self.assertEqual(S.rank(r,"p")[0]["entrant"],"X")
    def test_rank_needs_two(self): self.assertIn("UNRANKED",S.rank([dict(entrant="X",protocol_id="p",scored_by="l",score=1)],"p"))
unittest.main()
