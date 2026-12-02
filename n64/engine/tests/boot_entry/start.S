.set noreorder
.section .text, "ax"
.globl _start
_start:
    lui   $t0, 0xa020
    lui   $t1, 0x4d52
    ori   $t1, $t1, 0x3634
    sw    $t1, 0($t0)
    move  $t2,$zero
loop:
    addiu $t2,$t2,1
    sw    $t2,4($t0)
    b     loop
    nop
