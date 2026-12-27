"""Verified starting images without importing the entire history of event compilers."""
from typing import NamedTuple
from . import checkpoint


class Image(NamedTuple):
    name: str
    SHA: str

    def read(self):
        return checkpoint.staged(self.name,self.SHA)


HONEYDEW=Image('Honeydew','63b5de333fa2196f4f5ab7611922c59af10aef4f603a7f60109403d70b108b36')
WINTERGREEN=Image('Wintergreen','2e0b8c19e64487b2c0b0db6beaee2b8702fb2cc086b9c63bdc00295682ed03a3')
LOCUST=Image('Locust','ef6c73fb2f252bebdba3b14c100e039f180066c4ae3ee01d7d4d611ab4d198e3')
HICKORY=Image('Hickory','c889234cc8faad920adcddaac7344d1eae038789c3da816de95e51ba19acf173')
MULBERRY=Image('Mulberry','ea54f1d8583ed73b69dd1debcb1ec10720227f49095d3fa8c0f00d4d6ec0b70a')
WALNUT=Image('Walnut','732b1b9691ff02961658a1c85444d5db5ac7d6f71858b98d862db2db0e9afac0')
OAK=Image('Oak','de4ec279e50a3629e3d695a9ac787c3dc21ef7fe1e92dcb7b44e6a9014729745')
PECAN=Image('Pecan','cf48cc3efaf11f9997df7bde039f1662f718a66f394ce00ee54393d839b3b489')
ACORN=Image('Acorn','07804256e284de7d427fcf55b77e07bf7392165c3c76a27b2407c443a63a8eab')
MARULA=Image('Marula','859d736e20cd6801b478511a4287d814da8a6acbcb453f8f41818c6db2e46f10')
GUAVA=Image('Guava','f878e1e0492170cbaad4c29e2f033f7001be158cbf422a617e7ab9702c2402bd')
PAPAYA=Image('Papaya','eb7ceb245995c4b6d0c7fdd1cadbdb09ec6f5d6991b9db4f70ee6cc0f2aa3e0f')
LYCHEE=Image('Lychee','cf4ff8fe06502508a64f523ab9834850ea560d21720392882540d3df8047d635')
KIWI=Image('Kiwi','4a116c3ef47a6477927988d5d349ef25f7d88995bcbcca1e8c8a11dfa6575bbb')
APRICOT=Image('Apricot','a18e1ebf540b36cd36e77707a0e10160a209235dcf20c1e0e8a5d9dbec39e15b')
PLUM=Image('Plum','3ad1e0e3b8aeceb614eba63287f4f2ac8a7f1068eebf56df8a3d34fdd1cb4fd3')
FIG=Image('Fig','736d07e4ce24ac76a0f5af8b83bdb0d535a7d382f22151646f7e59664f2ee7bf')
CITRON=Image('Citron','8bd6975fb13d6d58761e3740dfed6f0838316b9318ceda4be8e0929552bdb987')
PERSIMMON=Image('Persimmon','9f15195743a49bb105c22eec2a05cfcacb0ed83347afe69f5a74b3994898ca92')
MEDLAR=Image('Medlar','a25b87361a7fbeb45dffb38caedcb2c0e4108c776933c380dab6b3d9ba29901a')
DAMSON=Image('Damson','f3169b9b3f40283310d0b43d4ca8898e5e3c70ffbec70b0222e46d32fc75895d')
BLACKBERRY=Image('Blackberry','decd9d7fafe669a68df0338cb7ce60dd8381516642a06942067a2609ad2b506d')
