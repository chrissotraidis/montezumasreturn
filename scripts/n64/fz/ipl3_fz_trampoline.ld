/* MR64 FZ compatibility loader behind libdragon's signed IPL3 trampoline.
 *
 * Bytes 0x40-0x1000 hold libdragon's pre-signed trampoline, so consoles and
 * accurate emulators accept the cartridge. The trampoline copies the real
 * IPL3 from ROM 0x1040 into DMEM and runs it. That IPL3 is the FZ build from
 * libdragon-fz.patch: stage 1 in DMEM, stages 2 and 3 linked at 0x807F8000.
 */
OUTPUT_FORMAT ("elf32-bigmips", "elf32-bigmips", "elf32-littlemips")
OUTPUT_ARCH (mips)
EXTERN (_start)
ENTRY (_start)

MEMORY
{
    rom  : ORIGIN = 0xB0000000, LENGTH = 65536
    dmem : ORIGIN = 0xA4000000, LENGTH = 4096
}

SECTIONS {
    /DISCARD/ : { *(.MIPS.abiflags) }

    .text.prologue 0xB0000000 : {
        KEEP(*(.header))
        KEEP(*(.text.boot_trampoline))
        KEEP(*(.text.ique_trampoline))
    } > rom

    .text.dmem 0xA4000040 : AT ( 0xB0001040 ) {
        LONG(0x3044d236);
        KEEP(*(.stage1.pre))
        KEEP(*(.stage1))
        . = ALIGN(16);
        KEEP(*(.banner))
        build/ipl3.o       (.text .text.* .data .rodata .rodata.*)
        build/rdram.o      (.text .text.* .data .rodata .rodata.*)
        build/minidragon.o (.text .text.* .data .rodata .rodata.*)
        build/entropy.o    (.text .text.* .data .rodata .rodata.*)
        *(.bss)
        . = ALIGN(8);
    } > dmem

    .text.stage2hdr 0xB0001040 + SIZEOF ( .text.dmem ) : {
        __stage2_start = .;
        LONG(__stage2_end - __stage2_vma);
        LONG(0);
    } > rom

    .text.stage23 0x807F8000 : AT ( 0xB0001048 + SIZEOF ( .text.dmem ) ) {
        __stage2_vma = .;
        KEEP(build/loader.o(.text.stage2))
        KEEP(build/loader.o(.text .text.* .rodata .rodata.*))
        KEEP(build/loader.o(.data .data.*))
        KEEP(build/cleanup.o(.text .text.* .data .rodata .rodata.*))
        . = ALIGN(8);
        __stage2_end = .;
    }
}
