"""Native missing-name fallback uses source order, not converted image order."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src.formats.temple import Texture
from n64.tools.mr64conv import Converter, NO_TEXTURE


class TextureFallbackTests(unittest.TestCase):
    def converter(self,first='FIRST'):
        c=Converter.__new__(Converter)
        c.txl={first:Texture(2,2,bytes((20,40,60,255))*4),
               'SECOND':Texture(2,2,bytes((90,80,70,255))*4)}
        c.textures={};c.images=[];c.entries=set();c.warnings=[]
        return c

    def test_missing_names_share_first_source_texture(self):
        c=self.converter()
        self.assertEqual(c.texture('SECOND'),0)
        self.assertEqual(c.texture('MISSING'),1)
        self.assertEqual(c.texture('OTHER_MISSING'),1)
        self.assertEqual(c.texture('MISSING'),1)
        self.assertEqual(c.images[1][0],'FIRST')
        self.assertEqual(c.images[1][1].getpixel((0,0)),(20,40,60,255))
        self.assertEqual(len(c.images),2)
        self.assertEqual(len(c.warnings),2)

    def test_explicit_null_is_untextured_even_with_fallback(self):
        c=self.converter('NULL')
        for name in (None,'NULL','null'):
            self.assertEqual(c.texture(name),NO_TEXTURE)
        self.assertEqual(c.images,[])
        self.assertEqual(c.texture('MISSING'),0)
        self.assertEqual(c.texture('ANOTHER'),0)
        self.assertEqual(c.texture('NULL'),NO_TEXTURE)
        self.assertNotIn('NULL',c.textures)
        self.assertEqual(len(c.images),1)

    def test_standalone_texture_precedes_fallback(self):
        c=self.converter();c.entries={'LOCAL.3DF'};c.palette=b'palette'
        c.archive=SimpleNamespace(read=lambda _:b'image')
        with patch('n64.tools.mr64conv.parse_3df',return_value=c.txl['SECOND']) as parse:
            self.assertEqual(c.texture('LOCAL'),0)
            parse.assert_called_once_with(b'image',indexed_palette=b'palette')
        self.assertEqual(c.images[0][0],'LOCAL')
        self.assertEqual(c.warnings,[])

    def test_missing_table_fails_explicitly(self):
        c=self.converter();c.txl={}
        with self.assertRaisesRegex(ValueError,'without a loaded fallback'):
            c.texture('MISSING')
