from subprocess import Popen, PIPE
from os import listdir
from datetime import datetime
import os.path, csv

INPUT = os.getcwd() + '/exe/'
OUTPUT = os.getcwd() + '/csv/'
ERROR = os.getcwd() + '/error/'
CSV_FILE = OUTPUT + 'dataset_after_run.csv'
attributes = []
data = {}

def command_size(command, input_size, nice_value):
    global data
    s = Popen(command, shell=True, stdout=PIPE).stdout
    lines = list(s)
    data['.text'] = int(lines[1].split()[0])
    data['.data'] = int(lines[1].split()[1])
    data['.bss'] = int(lines[1].split()[2])
    data['.input_size'] = int(input_size)
    data['.nice_value'] = int(nice_value)

def command_readelf(command):
    global data
    s = Popen(command, shell=True, stdout=PIPE).stdout
    lines = [line.decode() for line in s]  # Convert bytes to string

    count = int(lines[0].split(' ')[2])
    required_keys = ['.interp','.note.ABI-tag','.note.gnu.build-id', '.gnu.hash', '.dynsym', '.dynstr', '.gnu.version', '.gnu.version_r', '.rela.dyn', '.rela.plt', '.init', '.plt', '.plt.got','.fini', '.rodata', '.eh_frame_hdr', '.eh_frame', '.init_array', '.fini_array', '.jcr', '.dynamic', '.got', '.got.plt', '.comment', '.shstrtab', '.symtab', '.strtab']
    
    for i in range(1, count):
        line = lines[4+i].split()
        if i <= 9 and line[2] in required_keys:
            data[line[2]] = int(line[6], 16)
        elif line[1] in required_keys:
            data[line[1]] = int(line[5], 16)

def create_csv_row(file):
    global attributes, data
    li = []
    keys = sorted(data.keys())

    if not attributes:
        attributes = keys + ['start_time', 'end_time', 'total_time']
    
    for key in keys:
        li.append(data[key])
    return [file.split('_')[0]] + li

def run_set(path):
    global attributes
    for file in os.listdir(path):
        try:
            print(f'Processing {file}')
            data.clear()
            run = './' + file + ' & wait'
            command_readelf(f'readelf -SW {path + file}')
            command_size(f'size {path + file}', file.split('_')[1], file.split('_')[2])
            output_1 = create_csv_row(file)
            
            output_2 = Popen(run, stdout=PIPE, shell=True, cwd=path).communicate()[0].strip()
            output_2 = output_2.decode().split(',')[1:]  # Convert bytes to string before split
            output_2 = [int(x) for x in output_2]
            
            if len(output_1 + output_2) != 34:
                raise Exception('Less attributes')
            
            with open(CSV_FILE, 'a') as f:
                w = csv.writer(f, dialect='excel')
                if os.stat(CSV_FILE).st_size == 0:
                    w.writerow(['id'] + attributes)
                w.writerow(output_1 + output_2)

            # Delete the executable after successful processing
            os.remove(path + file)

        except Exception as e:
            print(f'Error processing {file}: {e}')
            with open(ERROR + 'error.txt', 'a') as f:
                f.write(f'{datetime.now()}\tProcessing Error\t{file}\t{e}\n')


def main():
    if not os.path.exists(OUTPUT):
        os.makedirs(OUTPUT)
    if not os.path.exists(ERROR):
        os.makedirs(ERROR)
    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)  # Remove existing file to avoid duplicate headers
    
    directories = sorted(os.listdir(INPUT))
    for directory in directories:
        try:
            print(f'Running {directory}')
            run_set(INPUT + directory + '/')
        except Exception as e:
            print(f'Error running {directory}: {e}')
            with open(ERROR + 'error.txt', 'a') as f:
                f.write(f'{datetime.now()}\tRunning Error\t{directory}\t{e}\n')

if __name__ == "__main__":
    main()
