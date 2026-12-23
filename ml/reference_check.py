"""Local feasibility only. No weight requests or model execution."""
from pathlib import Path
import subprocess

# Rounded publisher shard sizes at https://huggingface.co/Qwen/Qwen3.5-4B/tree/main
SHARDS_GB = (5.33, 3.99)


def main():
    home = Path.home()
    paths = [Path("checkpoints/Qwen3.5-4B"), home / ".cache/huggingface/hub/models--Qwen--Qwen3.5-4B"]
    print("Checkpoint in checked paths", any(path.is_dir() for path in paths))
    output = subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total",
                                      "--format=csv,noheader,nounits"], text=True)
    for line in output.splitlines():
        name, mib = line.rsplit(",", 1)
        capacity = int(mib) * 1024**2 / 1e9
        print(name, "device GB", capacity, "approximate weight GB", sum(SHARDS_GB),
              "weights alone fit", sum(SHARDS_GB) <= capacity)


if __name__ == "__main__":
    main()
