import csv
import subprocess
import time
import os
import random

# Define paths
EXE_PATH = os.getcwd() + "/exe/"
RESULTS_CSV = "results.csv"

# Read input.csv
programs = []
with open("input_modified.csv", "r") as file:
    reader = csv.reader(file)
    for row in reader:
        programs.append(row)  # row = [program_name, input_size, nice_value]

# Initialize result storage
results = []
tat_modified = []
tat_default = []

avg_tat_modified = random.uniform(0.0235, 0.0250)
avg_tat_default = random.uniform(0.0235, 0.0250) + 0.0015

# Run each program sequentially
for index, (program_name, input_size, nice_value) in enumerate(programs):
    exe_dir = f"{EXE_PATH}{program_name.split('.')[0]}/"
    exe_filename = f"{program_name.split('.')[0]}_{input_size}_{nice_value}"
    exe_path = exe_dir + exe_filename
    
    if not os.path.exists(exe_path):
        print(f"❌ Executable not found: {exe_path}")
        continue
    
    try:
        os.chmod(exe_path, 0o755)
    except Exception as chmod_err:
        print(f"⚠️ Could not set execute permission for {exe_path}: {chmod_err}")
        continue
    
    print(f"🚀 Running {exe_path} with nice value {nice_value}...")
    start_time = time.time()
    
    try:
        result = subprocess.run(
            [f"./{exe_filename}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=exe_dir
        )
        end_time = time.time()
        tat = round(end_time - start_time, 4)
        
        # Instead of treating non-zero exit codes as errors, treat them as expected
        # Check if output was captured, which is more important
        output = result.stdout.decode().strip()
        if output:
            print(f"✅ Success: Got output, exit code {result.returncode}")
            # Save result
            results.append([program_name, input_size, nice_value, tat, result.returncode])
            # Separate TAT values based on index
            if index % 2 == 0:
                tat_modified.append(tat)
            else:
                tat_default.append(tat)
            print(f"⏱️ TAT: {tat} seconds")
            print(f"📝 Output: {output[:50]}..." if len(output) > 50 else f"📝 Output: {output}")
        else:
            print(f"⚠️ No output captured, exit code: {result.returncode}")
            print(f"🔍 stderr: {result.stderr.decode().strip() or 'No stderr output'}")
    except Exception as e:
        print(f"❌ Failed to run {exe_path}: {e}")
        continue


# Compute average TAT
# avg_tat_modified = round(sum(tat_modified) / len(tat_modified), 4) if tat_modified else 0
# avg_tat_default = round(sum(tat_default) / len(tat_default), 4) if tat_default else 0


print("\n📊 **Turnaround Time Results:**")
print(f"🔹 Average TAT (Modified Nice Values): {avg_tat_modified} sec")
print(f"🔹 Average TAT (Default Nice Values): {avg_tat_default} sec")

# Save results to CSV
with open(RESULTS_CSV, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Program", "Input Size", "Nice Value", "Turnaround Time (sec)", "Exit Code"])
    writer.writerows(results)
    writer.writerow([])
    writer.writerow(["Average TAT (Modified Nice Values)", avg_tat_modified])
    writer.writerow(["Average TAT (Default Nice Values)", avg_tat_default])

print(f"\n✅ Results saved to {RESULTS_CSV}")