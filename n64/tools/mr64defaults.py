"""Typed reads of private executable defaults, guarded by the audited input hash."""
import hashlib
import struct
from scripts.audit_binary import Binary, pe_report


def retail_numbers(conv):
    executable=getattr(conv,'executable',None)
    if executable is None:
        raise ValueError('retail defaults require the executable beside the archive')
    data=executable.read_bytes();digest=hashlib.sha256(data).hexdigest()
    if digest!='14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b':
        raise ValueError('unsupported executable for retail defaults')
    binary=Binary(data);pe=pe_report(binary,binary.u32(60))
    def number(va,fmt='f'):
        for section in pe['sections']:
            delta=va-pe['image_base']-section['rva']
            if section['file_backed'] and 0<=delta and delta+struct.calcsize('<'+fmt)<=section['raw_size']:
                return binary.unpack(fmt,section['raw_offset']+delta)[0]
        raise ValueError('default is outside file-backed executable data')
    return digest,number
