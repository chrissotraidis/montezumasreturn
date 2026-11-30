import struct
import unittest

from src.formats.temple import (
    ResourceError, parse_3df, parse_level, parse_palette, parse_static_vrx, parse_txl,
    parse_world_portals, room_bsp,
)


class TempleFormatTests(unittest.TestCase):
    def test_room_collision_directives_preserve_render_faces(self):
        from types import SimpleNamespace
        from n64.tools.mr64conv import Converter
        data=(b"ClumpBegin\nVertex 0 0 0 UV 0 0\nVertex 1 0 0 UV 1 0\n"
              b"Vertex 0 0 1 UV 0 1\nTriangle 1 2 3 0\n##NOCOLLIDE\n"
              b"Triangle 1 2 3 0\n##COLLIDE\nTriangle 1 2 3 0\nClumpEnd\nModelEnd\n")
        mesh=parse_static_vrx(data)
        self.assertEqual([face.collide for face in mesh.faces],[True,False,True])
        self.assertEqual(len(mesh.faces),3)
        conv=Converter.__new__(Converter)
        conv.archive=SimpleNamespace(read=lambda name:data)
        conv.textures={}
        room=SimpleNamespace(name='ROOM',translation=(0,0,0))
        collision = conv.collision(room)
        self.assertEqual(len(collision),2*56)
        drum=data.replace(b"##NOCOLLIDE\n",b"##NOCOLLIDE\nTexture NEWDRUM1\n")
        conv.archive=SimpleNamespace(read=lambda name:drum)
        # Visual drum skins remain nonsolid; authored bumper objects provide
        # their response rather than a texture-name collision exception.
        collision = conv.collision(room)
        self.assertEqual(len(collision),2*56)
        self.assertEqual([collision[i + 54:i + 56] for i in range(0, len(collision), 56)], [b'\0\0'] * 2)

    def test_authored_planes_keep_coincident_room_faces_distinct(self):
        from types import SimpleNamespace
        from n64.tools.mr64conv import Converter

        mesh = (b"CLUMPBEGIN\nVERTEX 0 0 0 UV 0 0\nVERTEX 1 0 0 UV 1 0\n"
                b"VERTEX 0 0 1 UV 0 1\nTRIANGLE 1 2 3 0\nTRIANGLE 1 2 3 0\n"
                b"PLANE 0 1 0 0 0 0 2 0 1 0 Root\n"
                b"PLANE 0 -1 0 0 0 0 0 0 2 0\nCLUMPEND\nMODELEND\n")
        conv = Converter.__new__(Converter)
        conv.archive = SimpleNamespace(read=lambda name: mesh)
        conv.textures = {}
        room = SimpleNamespace(name="ROOM", translation=(1, 2, 3))
        legacy = conv.collision(room)
        authored = conv.collision(room, authored=True)
        self.assertEqual(len(authored), len(legacy))
        for i, direction in enumerate((-1, 1)):
            start = i * 56
            self.assertEqual(authored[start:start+36], legacy[start:start+36])
            self.assertEqual(struct.unpack_from(">4fHH", authored, start+36),
                             (0, direction, 0, 2 * direction, 65535, 0x4000))

    def test_authored_contact_mode_is_optional_in_the_room_header(self):
        from types import SimpleNamespace
        from n64.tools.mr64conv import Converter

        conv = Converter.__new__(Converter)
        room = SimpleNamespace(name="ROOM", translation=(0, 0, 0), neighbors=[None] * 6)
        conv.level = SimpleNamespace(rooms=[room])
        conv.images = []
        mesh = [((0, 0, 0), (1, 1, 1), (0,) * 6, 1, [], 0, 0)]
        payload = [(b"", b"")]
        old, _ = conv._pack_level(mesh, payload)
        authored, _ = conv._pack_level(mesh, payload, authored_contacts=True)
        self.assertEqual(old[12 + 87], 0)
        self.assertEqual(authored[12 + 87], 1)
        self.assertEqual(authored[:99] + authored[100:], old[:99] + old[100:])

    def test_model_collision_directives_can_change_within_one_part(self):
        from types import SimpleNamespace
        from src.formats.model import parse_model
        from n64.tools.mr64conv import Converter
        data=(b"ObjectBegin pad 0 0 0 2\nVertex 0 0 0 UV 0 0\n"
              b"Vertex 1 0 0 UV 1 0\nVertex 0 0 1 UV 0 1\n"
              b"Triangle 1 2 3 0\n##NOCOLLIDE\nTriangle 1 2 3 0\n"
              b"##COLLIDE\nTriangle 1 2 3 0\nObjectEnd\n"
              b"ClumpBegin\nObject pad\nClumpEnd\nModelEnd\n")
        model=parse_model(data);part=model.parts['PAD']
        self.assertTrue(part.collide)
        self.assertEqual([face.collide for face in part.faces],[True,False,True])
        conv=Converter.__new__(Converter);conv.texture=lambda name:65535
        self.assertEqual(len(conv.model_collision(model)),2*56)
        hidden=parse_model(data.replace(b"Triangle 1 2 3 0\n##NOCOLLIDE",b"##NOCOLLIDE\nTriangle 1 2 3 0\n##NOCOLLIDE").replace(b"##COLLIDE\n",b"##NOCOLLIDE\n"))
        self.assertFalse(hidden.parts['PAD'].collide)
        self.assertEqual(len(conv.model_collision(hidden)),0)
        self.assertEqual(len(hidden.parts['PAD'].faces),3)

    def test_row_basis_mesh_collision_matches_rotated_platform_height(self):
        from dataclasses import replace
        from n64.tools.mr64conv import Converter
        from src.formats.model import parse_model

        model = parse_model(b"ObjectBegin pad 0 0 0 2\nVertex 0 -1 -2 UV 0 0\n"
                            b"Vertex 1 -1 -2 UV 1 0\nVertex 0 1 -2 UV 0 1\n"
                            b"Triangle 1 2 3 0\nObjectEnd\nClumpBegin\nObject pad\nClumpEnd\nModelEnd\n")
        model.nodes[-1] = replace(model.nodes[-1], rotation=(1,0,0, 0,0,-1, 0,1,0),
                                  translation=(0,2,0))
        conv = Converter.__new__(Converter)
        conv.texture = lambda _: 65535
        corrected = struct.unpack_from(">9f", conv.model_collision(model, row_basis=True))
        legacy = struct.unpack_from(">9f", conv.model_collision(model))
        self.assertEqual(corrected[1::3], (0, 0, 0))
        self.assertEqual(legacy[1::3], (4, 4, 4))

    def test_native_missing_neighbor_keeps_other_slots_and_room_order(self):
        data = (b"ROOM A 0 0 0 NULL missing B A missing NULL\n"
                b"ROOM B 1 2 3 A NULL NULL NULL NULL NULL\n")
        with self.assertRaisesRegex(ResourceError, "absent room MISSING"):
            parse_level(data)
        unresolved = []
        level = parse_level(data, unresolved_links=unresolved)
        self.assertEqual([r.name for r in level.rooms], ["A", "B"])
        self.assertEqual(level.rooms[0].neighbors, (None, None, "B", "A", None, None))
        self.assertEqual(level.rooms[1].neighbors[0], "A")
        self.assertEqual(len(unresolved), 2)
        self.assertIn("slot 1", unresolved[0])
        self.assertIn("slot 4", unresolved[1])

    def test_rooms_and_links_preserve_world_coordinates(self):
        level = parse_level(b"ROOM first 1 2 3 NULL second NULL NULL NULL NULL\r\n"
                            b"ROOM second 2.5 -4 6 first NULL NULL NULL NULL NULL\r\n\x1a")
        self.assertEqual(level.rooms[0].neighbors[1], "SECOND")
        self.assertEqual(level.rooms[1].translation, (2.5, -4., 6.))

    def test_timed_level_preserves_objectives(self):
        level = parse_level(b"TIMER 50\nMESSAGE CROSSxBRIDGE\nMESSAG1 ALT\n"
                            b"ROOM A 0 0 0 NULL NULL NULL NULL NULL NULL")
        self.assertEqual((level.timer, level.messages), (50, ("CROSS BRIDGE", "ALT")))
        for limit in (b"0", b"-1", b"65536", b"nan"):
            with self.subTest(limit=limit), self.assertRaises(ResourceError):
                parse_level(b"TIMER " + limit + b"\nROOM A 0 0 0 NULL NULL NULL NULL NULL NULL")

    def test_null_movie_clears_only_its_own_slot(self):
        room = b"ROOM A 0 0 0 NULL NULL NULL NULL NULL NULL\n"
        movies = b"POSTFLIC FIRST.FLM\nPOSTFLIC_PERFECT OTHER.FLM\nPOSTFLIC NULL\n"
        self.assertEqual(parse_level(room + movies).movies, {"POSTFLIC_PERFECT": "OTHER.FLM"})
        with self.assertRaisesRegex(ResourceError, "invalid FLM reference"):
            parse_level(room + b"POSTFLIC NONE")

    def test_mesh_retains_uv_and_face_surface_state(self):
        mesh = parse_static_vrx(
            b"## CAMERA 1 2 3 0\r\n"
            b"CLUMPBEGIN\nVERTEX 0 0 0 UV 0 0\nVERTEX 1 0 0 UV 2 0\n"
            b"VERTEX 0 0 1 UV 0 -1\nTEXTURE STONE\nTRIANGLE 1 2 3 0\n"
            b"OPACITY .5\nTRIANGLE 1 3 2 0\nCLUMPEND\nMODELEND\n"
        )
        self.assertEqual(mesh.camera_hint, (1., 2., 3., 0.))
        self.assertEqual(mesh.faces[0].indices, (0, 1, 2))
        self.assertEqual(mesh.faces[0].surface.texture, "STONE")
        self.assertEqual(mesh.faces[0].surface.opacity, 1.)
        self.assertEqual(mesh.faces[1].surface.opacity, .5)
        self.assertEqual(mesh.vertices[2].uv, (0., -1.))
        with self.assertRaisesRegex(ResourceError, "out-of-range"):
            parse_static_vrx(b"CLUMPBEGIN\nVERTEX 0 0 0 UV 0 0\nTRIANGLE 0 1 1 0\n")

    def test_indexed_texture_layout_and_palette(self):
        palette = parse_palette(b"PAL 256\r\n" + b"".join(
            f"{i} 100 255\r\n".encode("ascii") for i in range(256)
        ))
        # 2x2 base plus a 1x1 mip; followed by a distinct texture record.
        data = b"STONE\0XX" + struct.pack("<I", 1) + b"\x04\x03\x02\x01\x00"
        data += b"SAND\0XYZ" + struct.pack("<I", 0) + b"\x00"
        textures = parse_txl(data, palette)
        self.assertEqual((textures["STONE"].width, textures["STONE"].height), (2, 2))
        self.assertEqual(textures["STONE"].rgba, b"".join(
            bytes((i, 100, 255, 255)) for i in (4, 3, 2, 1)
        ))
        self.assertEqual(len(textures["SAND"].rgba), 4)
        with self.assertRaisesRegex(ResourceError, "truncated"):
            parse_txl(data[:-1], palette)

    def test_portal_coordinates_and_linked_bsp_lists(self):
        portals = parse_world_portals(
            b"WORLD_COORDS true\nEAST {\n? 2 0 0\n? 2 1 0\n? 2 1 1\n? 2 0 1\n}\n"
        )
        self.assertEqual(portals[0].direction, "EAST")
        self.assertEqual(portals[0].corners[2], (2., 1., 1.))
        data = (b"CLUMPBEGIN\nVERTEX 0 0 0 UV 0 0\nVERTEX 1 0 0 UV 1 0\n"
                b"VERTEX 0 0 1 UV 0 1\nTRIANGLE 1 2 3 2\nTRIANGLE 1 3 2 0\n"
                b"PLANE 0 1 0 0 0 0 0 0 1 0 Root\nCLUMPEND\nMODELEND\n")
        self.assertEqual(room_bsp(parse_static_vrx(data)), (1, ((0, 1),)))
        with self.assertRaisesRegex(ResourceError, "cyclic BSP face"):
            room_bsp(parse_static_vrx(data.replace(b"TRIANGLE 1 3 2 0", b"TRIANGLE 1 3 2 1")))

    def test_glide_1555_big_endian_color_and_alpha(self):
        header = b"3df v1.1\nargb1555\nlod range: 1 2\naspect ratio: 2 1\n"
        image = parse_3df(header + struct.pack(">3H", 0xfc00, 0x03e0, 0xffff))
        self.assertEqual((image.width, image.height), (2, 1))
        self.assertEqual(image.rgba, b"\xff\x00\x00\xff\x00\xff\x00\x00")
        with self.assertRaisesRegex(ResourceError, "size disagrees"):
            parse_3df(header + b"\0")


if __name__ == "__main__":
    unittest.main()
