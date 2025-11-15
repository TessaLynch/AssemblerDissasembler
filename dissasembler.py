#!/usr/bin/env python3
import sys

# for labels, traverse the mch, if i encounter a label, map it, and call it "label1"
# if beq, bne, j, or jal have that same decimal, then match it with the map and replace it with label1


register_map = {
    0: "zero", 1: "at", 2: "v0", 3: "v1",
    4: "a0", 5: "a1", 6: "a2", 7: "a3",
    8: "t0", 9: "t1", 10: "t2", 11: "t3", 12: "t4", 13: "t5", 14: "t6", 15: "t7",
    16: "s0", 17: "s1", 18: "s2", 19: "s3", 20: "s4", 21: "s5", 22: "s6", 23: "s7",
    24: "t8", 25: "t9", 26: "k0", 27: "k1", 28: "gp", 29: "sp", 30: "fp", 31: "s8", 32: "ra",
}

#I-type
opcodes = {
   "001000": "addi",
    "100011": "lw",
    "101011": "sw",
     "001111": "lui",
    "000100": "beq",
    "000101": "bne",
    "001010": "slti",
    "000010": "j",
    "000011": "jal"
}

#didn't use a map for R-type, just did it by a lot of if-statements

#takes label map as well as current line to help with j, jal, bne, and beq
def translate_line(line, label_map, instruction_number):
    line = line.strip()
    
    if line == "00000000000000000000000000000000":
        return ""

    opcode = line[:6]
    rest = line[6:]

    # checking opcode for I-type
    if opcode == "001000":
        #addi
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        return f"{opcodes[opcode]} ${register_map[rt]}, (${register_map [rs]}), {imm}\n"
    if opcode == "100011":
        #lw
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        return f"{opcodes[opcode]} ${register_map[rt]}, {imm}(${register_map [rs]})\n"
    if opcode == "101011":
        #sw
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        return f"{opcodes[opcode]} ${register_map[rt]}, {imm}(${register_map [rs]})\n"
    if opcode == "001111":
        #lui
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        return f"{opcodes[opcode]} ${register_map[rt]}, {imm}\n"
    if opcode == "001010":
        #slti
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        return f"{opcodes[opcode]} ${register_map[rt]}, (${register_map [rs]}) {imm}\n"

    if opcode == "000100":
        #beq
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        x = instruction_number + imm + 1
        label = label_map.setdefault(x, f"label{x}")
        return f"{opcodes[opcode]} ${register_map[rs]}, (${register_map [rt]}), {label}\n"
    if opcode == "000101":
        #bne
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        imm = int(rest[10:], 2)
        if imm & 0x8000:
            imm-=0x10000
        x = instruction_number + imm + 1
        label = label_map.setdefault(x, f"label{x}")
        return f"{opcodes[opcode]} ${register_map[rs]}, (${register_map [rt]}), {label}\n"

    if opcode == "000010":
        #j
        x = int (rest,2)
        label = label_map.setdefault(x, f"label{x}")
        return f"{opcodes[opcode]} {label}\n"
    if opcode == "000011":
        #jal
        x = int (rest,2)
        label = label_map.setdefault(x, f"label{x}")
        return f" {opcodes[opcode]} {label}\n"

    #r-type
    if opcode == "000000":
        rs = int(rest[0:5], 2)
        rt = int(rest[5:10], 2)
        rd = int(rest[10:15], 2)
        shamt = int(rest[15:20], 2)
        funct = rest[20:]
        if funct == "100000":
            #add
            return f"add ${register_map[rd]}, ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "100010":
            #sub
            return f"sub ${register_map[rd]}, ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "100100":
            #and
            return f"and ${register_map[rd]}, ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "100101":
            #or
            return f"or ${register_map[rd]}, ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "100110":
            #xor
            return f"xor ${register_map[rd]}, ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "101010":
            #slt
            return f"slt ${register_map[rd]}, ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "000010":
            #srl
            return f"srl ${register_map[rd]}, ${register_map[rt]}, {shamt}\n"
        if funct == "001000":
            #jr
            return f"jr ${register_map[rs]}\n"
        if funct == "011010":
            #div
            return f"div ${register_map[rs]}, ${register_map[rt]}\n"
        if funct == "010000":
            #mfhi
            return f"mfhi ${register_map[rd]}\n"
        if funct == "001100":
            #syscall
            return f"syscall\n"

    return f"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n"

def main(argv):
    if len(argv) < 3:
        print("Usage: assembler.py <input.asm> <output.mc>")
        sys.exit(1)
    in_path, out_path = argv[1], argv[2]

    label_map = {}
    instruction_number = 0

    with open(in_path, "r") as fin, open(out_path, "w") as fout:
        for line_number, line in enumerate(fin, start=1):
                line = line.strip()
                if line == "00000000000000000000000000000000":
                    fout.write(f"{label_map.setdefault(instruction_number, f'label{instruction_number}')}:\n")
                else:
                    instruction_number +=1
                    fout.write(translate_line(line, label_map, instruction_number))

if __name__ == "__main__":
    main(sys.argv)