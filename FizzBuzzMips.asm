addi $t0, $zero, 1
addi $t1, $zero, 101

Loop:
#check divisible by 15
addi $t2, $zero, 15
div $t0, $t2
#remainder goes into $t3
mfhi $t3
beq $t3, $zero, PrintFizzBuzz

#check divisible by 5
addi $t2, $zero, 5
div $t0, $t2
mfhi $t3
beq $t3, $zero, PrintBuzz

#check divisible by 3
addi $t2, $zero, 3
div $t0, $t2
mfhi $t3
beq $t3, $zero, PrintFizz

#if else, print number
addi $v0, $zero, 1
add $a0, $t0, $zero
syscall
j NextTurn

PrintFizz: 
addi $v0, $zero, 11
addi $a0, $zero, 70
syscall
addi $a0, $zero, 105
syscall
addi $a0, $zero, 122
syscall
addi $a0, $zero, 122
syscall
j NextTurn

PrintBuzz:
addi $v0, $zero, 11
addi $a0, $zero, 66
syscall
addi $a0, $zero, 117
syscall
addi $a0, $zero, 122
syscall
addi $a0, $zero, 122
syscall
j NextTurn

PrintFizzBuzz:
addi $v0, $zero, 11
addi $a0, $zero, 70
syscall
addi $a0, $zero, 105
syscall
addi $a0, $zero, 122
syscall
addi $a0, $zero, 122
syscall

addi $a0, $zero, 66
syscall
addi $a0, $zero, 117
syscall
addi $a0, $zero, 122
syscall
addi $a0, $zero, 122
syscall
j NextTurn

NextTurn:
#print new line
addi $v0, $zero, 11
addi $a0, $zero, 10
syscall

#increment counter
addi $t0, $t0, 1
bne $t0, $t1, Loop
