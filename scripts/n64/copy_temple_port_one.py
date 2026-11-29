#!/usr/bin/env python3
"""Copy a standalone Temple port-one Pak between Gopher64 and ParaLLEl-N64.

Supply an existing save from each emulator as the source and target template.
The new file in the output directory keeps all target memory outside port one.
"""
import argparse
from pathlib import Path

if __package__:
    from .copy_temple_gopher_pak import pak_name, write_new_pak
else:
    from copy_temple_gopher_pak import pak_name, write_new_pak


PAK_BYTES = 32768


def read_container(review, path):
    gopher_name, save_id = pak_name(review)
    data = path.read_bytes()
    if path.name == gopher_name and len(data) == 4 * PAK_BYTES:
        return data, 0, save_id
    # ParaLLEl-N64 serializes 2 KiB EEPROM, four Paks, FlashRAM and SRAM.
    if path.name == "Temple-Demo.srm" and len(data) == 2048 + 4 * PAK_BYTES + 131072 + 32768:
        return data, 2048, save_id
    raise ValueError("expected the matching Gopher64 .mpk or ParaLLEl-N64 Temple-Demo.srm")


def copy_port_one(source_review, source, target_review, template, output_directory):
    donor, donor_offset, old_id = read_container(source_review, source)
    original, target_offset, new_id = read_container(target_review, template)
    if not old_id or old_id != new_id or donor_offset == target_offset:
        raise ValueError("expected compatible Temple reviews and different emulator save formats")
    updated = bytearray(original)
    updated[target_offset:target_offset + PAK_BYTES] = donor[donor_offset:donor_offset + PAK_BYTES]
    output_directory.mkdir(parents=True, exist_ok=True)
    return write_new_pak(output_directory / template.name, updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source_review", "source", "target_review", "template", "output_directory"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(copy_port_one(**vars(args)))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")
