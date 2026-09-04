from subprocess import Popen, PIPE
from datetime import datetime
import os
import shutil
import csv
import random

INPUT = os.getcwd() + '/programs/'
OUTPUT = os.getcwd() + '/exe/'
ERROR = os.getcwd() + '/error/'
codes = {}

'''
1. Writes new .c files with input size and nice value
2. Compiles and moves executables to separate folder
'''

def write(program_name, program_code, input_size, nice_value):
    global INPUT, OUTPUT

    new_path = os.path.join(OUTPUT, program_name)
    if not os.path.exists(new_path):
        os.makedirs(new_path)

    try:
        new_code = program_code[:]
        
        # Modify lines 9 and 10 for input size and nice value
        new_code[8] = f'#define INPUT_SIZE {input_size}\n'
        new_code[9] = f'#define NICE_VALUE {nice_value}\n'

        # Write modified C program
        with open(os.path.join(INPUT, program_name + '.c'), 'w') as w:
            w.writelines(new_code)
        
        # Compile the C program
        exe_path = f"{new_path}/{program_name}_{input_size}_{nice_value}"
        command = f"gcc {INPUT}{program_name}.c -o {exe_path}"
        
        process = Popen(command, stdout=PIPE, stderr=PIPE, shell=True)
        stdout, stderr = process.communicate()

        if stderr:
            print(f"❌ GCC Compilation Error for {program_name}_{input_size}_{nice_value}:\n{stderr.decode()}")
            with open(ERROR + 'error.txt', 'a') as f:
                f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - GCC Error - {program_name}_{input_size}_{nice_value}: {stderr.decode()}\n")
            return
        
        # ✅ Check if the executable was created
        if not os.path.exists(exe_path):
            print(f"⚠️ Warning: Executable {exe_path} was not created!")
            with open(ERROR + 'error.txt', 'a') as f:
                f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - Missing Executable - {exe_path}\n")
        else:
            print(f"✅ Successfully created: {exe_path}")

    except Exception as e:
        print(f"❌ Exception: {e}")
        shutil.rmtree(new_path)
        with open(ERROR + 'error.txt', 'a') as f:
            f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - Compilation Exception - {program_name}_{input_size}_{nice_value}: {str(e)}\n")


'''
Reads input C programs only once
'''
def read_codes():
    global INPUT, codes
    for file in os.listdir(INPUT):
        with open(os.path.join(INPUT, file)) as f:
            codes[file] = f.readlines()


def main():
    global INPUT, OUTPUT, codes
    
    # Clean up old exe directory
    if os.path.exists(OUTPUT):
        shutil.rmtree(OUTPUT)
    os.makedirs(OUTPUT)

    if not os.path.exists(ERROR):
        os.makedirs(ERROR)

    read_codes()
    
    with open('input_modified.csv', 'r') as csvfile:
        rows = csv.reader(csvfile)
        i = 0
        for row in rows:
            program_name, input_size, nice_value = row[0].split('.')[0], row[1], row[2]
            print(f"{i}. Compiling {program_name}_{input_size}_{nice_value}")
            write(program_name, codes[row[0]], input_size, nice_value)
            i += 1

    print("✅ Compilation complete. Check 'error/error.txt' for missing executables if any.")

if __name__ == "__main__":
    main()
