MIPS Assembler and Disassembler

Author: Tessa Lynch
Language: Python

Files Included:

assembler4.py       (assembler)
dissasembler.py      (disassembler)

FizzBuzzMips.asm      (original fizzbuzz assembly language program)

AssemblerOutput.mhc    (output of assembler, machine code)
DissasemblerOutput.asm  (output of dissasembler, MIPS)

README.txt              (README, CLI, and Explenation)

Explanation:
This project is an assembler and disassembler.
The assembler (assembler4.py) takes a functioning MIPS FizzBuzz (FizzBuzzMips.asm) and produces machine code (AssemblerOutput.mhc).
The disassembler then takes that machine code in AssemblerOutput.mhc and gives a functioning MIPS FizzBuzz (DissasemblerOutput.asm)
All of these files are available in this project folder to observe and test.
The assembler and disassembler cover the basic R-type, I-type and J-type instructions, which make it able to work for a fizzbuzz.
The assembler and disassembler uses maps to keep opcode/functions paired with the instruction type.
They also have a label map so that J, Jal, Beq, and Bne work.
They go line by line and use if statements to translate.

CLI for Testing:
python assembler4.py FizzBuzzMips.asm AssemblerOutput.mhc
python dissasembler.py AssemblerOutput.mhc DissasemblerOutput.asm

