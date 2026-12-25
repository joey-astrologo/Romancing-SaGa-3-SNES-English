from unittest import TestCase
from tools import thyme_bedroom as scene


class BedroomCase(TestCase):
    def test_pages_and_names(self):
        found=scene.verify()
        self.assertEqual([page['waits'] for page in found.values()],
                         [[(77578,77709)],[(77818,77825)],[(77858,77885),(77904,77915)],
                          [(77934,77945)],[(78040,78065),(78084,78095)]])
        self.assertEqual([cell for row in found.values()for cell in row['english'] if cell.startswith('*NPCname')],
                         ['*NPCname $06','*NPCname $06','*NPCname $00'])
        self.assertIn('Milady?',found[45990]['english'][0])

    def test_reject_missing_wait(self):
        image=bytearray(scene.t.read(scene.t.ALIGNED))
        image[0x42788b]=0
        with self.assertRaisesRegex(ValueError,'Changed bedroom script'):
            scene.source(image)
