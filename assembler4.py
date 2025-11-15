#!/usr/bin/env python3
import sys
import re


# is the last character a colon, thats a label
#make a map, label name no colon, line number
#check map to check line number

label_map = {}

register_map = {
    "zero": 0, "at": 1, "v0": 2, "v1": 3,
    "a0": 4, "a1": 5, "a2": 6, "a3": 7,
    "t0": 8, "t1": 9, "t2": 10, "t3": 11, "t4": 12, "t5": 13, "t6": 14, "t7": 15,
    "s0": 16, "s1": 17, "s2": 18, "s3": 19, "s4": 20, "s5": 21, "s6": 22, "s7": 23,
    "t8": 24, "t9": 25, "k0": 26, "k1": 27, "gp": 28, "sp": 29, "fp": 30, "s8": 31, "ra": 31,
}
#I-type
opcodes = {
    "addi": "001000",
    "lw":   "100011",
    "sw":   "101011",
    "lui":  "001111",
    "beq":  "000100",
    "bne":  "000101",
    "slti":  "001010",
    "j":  "000010",
    "jal":  "000011",
}

#r-type
functs = {
    "add":  "100000",
    "sub":   "100010",
    "and":  "100100",
    "or":  "100101",
    "xor":  "100110",
    "slt":  "101010",
    "sll":  "000000",
    "srl":  "000010",
    "jr":   "001000",
    "div": "011010",
    "mfhi": "010000",
    "syscall": "001100"
}

def to_bits(value: int, width: int) -> str:
    mask = (1 << width) - 1
    return format(value & mask, f"0{width}b")

def parse_register(token: str) -> int:
    if not token.startswith("$"):
        raise ValueError(f"Invalid register: {token}")
    name = token[1:].lower()
    if name.isdigit():
        num = int(name)
        if 0 <= num <= 31:
            return num
        raise ValueError(f"Register out of range: {token}")
    if name in register_map:
        return register_map[name]
    raise ValueError(f"Unknown register: {token}")

def strip_comments(line: str) -> str:
    return line.split("#", 1)[0].strip()

def parse_mem_operand(token: str) -> tuple[int, int]:
    m = re.fullmatch(r"([+-]?(?:0x[0-9a-fA-F]+|\d+))\(\s*(\$\w+)\s*\)", token)
    if not m:
        raise ValueError(f"Bad memory operand: {token}")
    offset_str, base_reg = m.groups()
    return int(offset_str, 0), parse_register(base_reg)

#takes label map as well as current line to help with j, jal, bne, and beq
def translate_line(line: str, label_map: dict, instruction_counter: int) -> str:
    line = strip_comments(line)
    if not line:
        return ""
    tokens = line.replace(",", " ").split()
    mnemonic = tokens[0].lower()

    #I-Type
    if mnemonic == "addi" and len(tokens) == 4:
        _, rt_tok, rs_tok, imm_tok = tokens
        opcode = opcodes[mnemonic]
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        imm_bits = to_bits(int(imm_tok, 0), 16)
        return f"{opcode}{rs_bits}{rt_bits}{imm_bits}\n"

    if mnemonic in ("lw", "sw") and len(tokens) == 3:
        _, rt_tok, mem_tok = tokens
        offset, base_reg = parse_mem_operand(mem_tok)
        opcode = opcodes[mnemonic]
        rs_bits = to_bits(base_reg, 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        imm_bits = to_bits(offset, 16)
        return f"{opcode}{rs_bits}{rt_bits}{imm_bits}\n"

    if mnemonic in ("lui") and len(tokens) == 3:
        _, rt_tok, imm_tok = tokens
        opcode = opcodes[mnemonic]
        rs_bits = "00000"
        rt_bits = to_bits(parse_register(rt_tok), 5)
        imm_bits = to_bits(int(imm_tok, 0), 16)
        return f"{opcode}{rs_bits}{rt_bits}{imm_bits}\n"

    if mnemonic in ("beq") and len(tokens) == 4:
        _, rs_tok, rt_tok, label_tok = tokens
        opcode = opcodes[mnemonic]
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        label_line_number = label_map[label_tok]
        offset = label_line_number - (instruction_counter + 1)
        imm_bits = to_bits(offset, 16)
        return f"{opcode}{rs_bits}{rt_bits}{imm_bits}\n"

    if mnemonic in ("bne") and len(tokens) == 4:
        _, rs_tok, rt_tok, label_tok = tokens
        opcode = opcodes[mnemonic]
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        label_line_number = label_map[label_tok]
        offset = label_line_number - (instruction_counter + 1)
        imm_bits = to_bits(offset, 16)
        return f"{opcode}{rs_bits}{rt_bits}{imm_bits}\n"

    if mnemonic in ("slti") and len(tokens) == 4:
        _, rt_tok, rs_tok, imm_tok = tokens
        opcode = opcodes[mnemonic]
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        imm_bits = to_bits(int(imm_tok, 0), 16)
        return f"{opcode}{rs_bits}{rt_bits}{imm_bits}\n"

# need to fix j and jal to work with the jump labels
    if mnemonic in ("j") and len(tokens) == 2:
        _, destination_tok = tokens
        opcode = opcodes[mnemonic]
        destination_tok = label_map[destination_tok]
        destination_bits = to_bits(destination_tok, 26)
        return f"{opcode}{destination_bits}\n"

    if mnemonic in ("jal") and len(tokens) == 2:
        _, destination_tok = tokens
        opcode = opcodes[mnemonic]
        destination_tok = label_map[destination_tok]
        destination_bits = to_bits(destination_tok, 26)
        return f"{opcode}{destination_bits}\n"

     # R-type
    if mnemonic == "add" and len(tokens) == 4:
        _, rd_tok, rs_tok, rt_tok = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = "00000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("sub") and len(tokens) == 4:
        _, rd_tok, rs_tok, rt_tok = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = "00000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("or") and len(tokens) == 4:
        _, rd_tok, rs_tok, rt_tok = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = "00000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("xor") and len(tokens) == 4:
        _, rd_tok, rs_tok, rt_tok = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = "00000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("slt") and len(tokens) == 4:
        _, rd_tok, rs_tok, rt_tok = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = "00000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("sll") and len(tokens) == 4:
        _, rd_tok, rt_tok, shamt_tok, = tokens
        opcode = "00000000000"
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = to_bits(int(shamt_tok, 0), 5)
        funct_bits = functs[mnemonic]
        return f"{opcode}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("srl") and len(tokens) == 4:
        _, rd_tok, rt_tok, shamt_tok = tokens
        opcode = "00000000000"
        rt_bits = to_bits(parse_register(rt_tok), 5)
        rd_bits = to_bits(parse_register(rd_tok), 5)
        shamt_bits = to_bits(int(shamt_tok, 0), 5)
        funct_bits = functs[mnemonic]
        return f"{opcode}{rt_bits}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("jr") and len(tokens) == 2:
        _, rs_tok, = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        shamt_bits =  "000000000000000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("div") and len(tokens) == 3:
        _, rs_tok, rt_tok = tokens
        opcode = "000000"
        rs_bits = to_bits(parse_register(rs_tok), 5)
        rt_bits = to_bits(parse_register(rt_tok), 5)
        shamt_bits =  "0000000000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rs_bits}{rt_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("mfhi") and len(tokens) == 2:
        _, rd_tok, = tokens
        opcode = "0000000000000000"
        rd_bits =  to_bits(parse_register(rd_tok), 5)
        shamt_bits =  "00000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{rd_bits}{shamt_bits}{funct_bits}\n"

    if mnemonic in ("syscall") and len(tokens) == 1:
        _, = tokens
        opcode = "00000000000000000000000000"
        funct_bits = functs[mnemonic]
        return f"{opcode}{funct_bits}\n"

    if mnemonic in ("nop") and len(tokens) == 1:
        return "0000000000000000000000000000000\n"
    #for labels
    return "00000000000000000000000000000000\n"

def main(argv):
    if len(argv) < 3:
        print("Usage: assembler.py <input.asm> <output.mc>")
        sys.exit(1)
    in_path, out_path = argv[1], argv[2]

    label_map= {}
    instruction_counter = 0
    #traverse code and map labels with the integer line number they represent
    with open(in_path, "r") as fin:
        for line_number, line in enumerate(fin, start=1):
            line = line.strip()
            if line.endswith(":"):
                label_map[line[:-1]] = instruction_counter
            else:
                instruction_counter +=1

    instruction_counter = 0
    with open(in_path, "r") as fin, open(out_path, "w") as fout:
            for line_number, line in enumerate(fin, start=1):
                try:
                    #inputs line, line number, and label map for labels
                    fout.write(translate_line(line, label_map, instruction_counter))
                    if not line.endswith(":"):
                        instruction_counter +=1
                except Exception as exc:
                    fout.write("XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX\n")
                    sys.stderr.write(f"[Line {line_number}] {exc}\n")


if __name__ == "__main__":
    main(sys.argv)
