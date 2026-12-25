import unittest

from tools import sorrel_target_survey as survey


class TargetSurvey(unittest.TestCase):
    def test_sources_and_widths(self):
        widths=survey.sources()
        self.assertEqual(widths,{'Caldawing':53,'Archanoid':53,'Helldiver':47,'Fleuret':39,
                                 'Evil Ogre':49,'Mikhail':37,'is way too strong...':102})
        for name,(_,_,_,_,(left,top,right,bottom),examples)in survey.TARGETS.items():
            self.assertEqual(widths[name]<=right-left,name!='Evil Ogre')
            self.assertEqual(bottom-top,16)
            for route,t in examples.items():
                self.assertIn(t,survey.STEPS[route])

    def test_frame_layout(self):
        raw=bytes(range(256))*448
        self.assertEqual(survey._crop(raw,(30,7,136,23)),(bytes(range(60,256))+bytes(range(16)))*16)

    @unittest.skipUnless((survey.ROOT/'survey.json').exists(),'Requires local Sorrel captures')
    def test_replay_evidence(self):
        result=survey.survey()
        self.assertEqual(result['samples'],{'thomas':2914,'khalid':1200})
        self.assertEqual((survey.ROOT/'index.html').read_text().count('<figure>'),10)
        totals={}
        for label,by_route in result['hits'].items():
            totals[label]=sum(map(len,by_route.values()))
            for hero,t in survey.TARGETS[label][5].items():
                self.assertIn(t,by_route[hero])
        self.assertEqual(totals,{'Caldawing':87,'Archanoid':48,'Helldiver':20,'Fleuret':20,'Evil Ogre':19})
