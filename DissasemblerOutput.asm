addi $t0, ($zero), 1
addi $t1, ($zero), 101
label2:
addi $t2, ($zero), 15
div $t0, $t2
mfhi $t3
beq $t3, ($zero), label47
addi $t2, ($zero), 5
div $t0, $t2
mfhi $t3
beq $t3, ($zero), label34
addi $t2, ($zero), 3
div $t0, $t2
mfhi $t3
beq $t3, ($zero), label21
addi $v0, ($zero), 1
add $a0, $t0, $zero
syscall
j label70
label18:
addi $v0, ($zero), 11
addi $a0, ($zero), 70
syscall
addi $a0, ($zero), 105
syscall
addi $a0, ($zero), 122
syscall
addi $a0, ($zero), 122
syscall
j label70
label28:
addi $v0, ($zero), 11
addi $a0, ($zero), 66
syscall
addi $a0, ($zero), 117
syscall
addi $a0, ($zero), 122
syscall
addi $a0, ($zero), 122
syscall
j label70
label38:
addi $v0, ($zero), 11
addi $a0, ($zero), 70
syscall
addi $a0, ($zero), 105
syscall
addi $a0, ($zero), 122
syscall
addi $a0, ($zero), 122
syscall
addi $a0, ($zero), 66
syscall
addi $a0, ($zero), 117
syscall
addi $a0, ($zero), 122
syscall
addi $a0, ($zero), 122
syscall
j label70
label56:
addi $v0, ($zero), 11
addi $a0, ($zero), 10
syscall
addi $t0, ($t0), 1
bne $t0, ($t1), label-18
