import aiohttp
import asyncio
import io
import os
import csv
import sys
import time
from tqdm.asyncio import tqdm
from Bio.PDB import MMCIFParser, is_aa
from Bio.SeqUtils import seq1
import requests

# =====================
# Tee 同步输出到文件
# =====================
class Tee(object):
    def __init__(self, filename, mode="w"):
        self.file = open(filename, mode)
        self.stdout = sys.stdout
    def write(self, data):
        self.file.write(data)
        self.stdout.write(data)
    def flush(self):
        self.file.flush()
        self.stdout.flush()
sys.stdout = Tee("output_CMH.out")

# =====================
# 全局配置
# =====================
os.makedirs("structures_with_CMH", exist_ok=True)
summary_csv = "structures_with_CMH_summary.csv"
summary_rows = []
summary_last_write = time.time()

processed_file = "processed_CMH_pdb_ids.txt"
processed_status = {}
if os.path.exists(processed_file):
    with open(processed_file, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 2:
                processed_status[parts[0]] = parts[1]
    print(f"Loaded {len(processed_status)} processed entries from {processed_file}")

# =====================
# 查询 PDB，获取所有含CMH的PDB ID（X射线或冷冻电镜，≤5Å）
# =====================
print("Querying PDB database for entries containing CMH...")

search_url = "https://search.rcsb.org/rcsbsearch/v2/query?json"
query_json = {
    "query": {
        "type": "group",
        "logical_operator": "and",
        "nodes": [
            {"type": "terminal", "service": "text", "parameters": {
                "attribute": "exptl.method",
                "operator": "in",
                "value": ["X-RAY DIFFRACTION", "ELECTRON MICROSCOPY"]
            }},
            {"type": "terminal", "service": "text", "parameters": {
                "attribute": "rcsb_entry_info.resolution_combined",
                "operator": "less_or_equal",
                "value": 5.0
            }},
            {"type": "terminal", "service": "text", "parameters": {
                "attribute": "entity_poly.rcsb_entity_polymer_type",
                "operator": "exact_match",
                "value": "Protein"
            }},
            {"type": "terminal", "service": "text", "parameters": {
                "attribute": "rcsb_polymer_entity_container_identifiers.chem_comp_monomers",
                "operator": "exact_match",
                "value": "CMH"
            }}
        ]
    },
    "return_type": "entry",
    "request_options": {"return_all_hits": True}
}

response = requests.post(search_url, json=query_json)
data = response.json()
pdb_ids = [result["identifier"] for result in data.get("result_set", [])]
print(f"Found {len(pdb_ids)} structures containing CMH.")

pdb_ids = [pid for pid in pdb_ids if pid not in processed_status or processed_status[pid] == "FAIL"]
print(f"Remaining {len(pdb_ids)} structures after skipping completed.")

if not pdb_ids:
    print("All PDB IDs have been processed. Nothing left to do. Exiting.")
    sys.exit(0)

# =====================
# 下载并处理
# =====================
parser = MMCIFParser(QUIET=True)

async def fetch_file(session, url, attempt=1):
    try:
        async with session.get(url, timeout=10) as resp:
            if resp.status == 200:
                return await resp.text()
            else:
                print(f"{url} got HTTP status {resp.status}, attempt {attempt}")
    except Exception as e:
        print(f"{url} fetch error on attempt {attempt}: {e}")
    return None

async def fetch_and_process(session, pdb_id, sem):
    global summary_last_write
    async with sem:
        print(f"Processing {pdb_id}...")

        file_formats = [
            (f"https://files.rcsb.org/download/{pdb_id}.pdb", ".pdb"),
            (f"https://files.rcsb.org/download/{pdb_id}.cif", ".cif"),
        ]

        downloaded_files = []
        for url, suffix in file_formats:
            pdb_text = None
            for attempt in range(5):
                pdb_text = await fetch_file(session, url, attempt+1)
                if pdb_text:
                    break
                await asyncio.sleep(0.5 * (2 ** attempt))
            
            if pdb_text:
                downloaded_files.append((suffix, pdb_text))

        if not downloaded_files:
            print(f"Failed to download {pdb_id}, will retry next time.")
            with open(processed_file, "a") as pf:
                pf.write(f"{pdb_id},FAIL\n")
            return

        primary_file = next((t for t in downloaded_files if t[0] == ".cif"), downloaded_files[0])
        pdb_io = io.StringIO(primary_file[1])
        try:
            structure = parser.get_structure(pdb_id, pdb_io)
        except Exception as e:
            print(f"Failed to parse {pdb_id}: {e}, will retry next time.")
            with open(processed_file, "a") as pf:
                pf.write(f"{pdb_id},FAIL\n")
            return

        # ✅ 修复后的 CMH 检查
        has_CMH = False
        for model in structure:
            for chain in model:
                for residue in chain:
                    if is_aa(residue, standard=False) and residue.resname.strip() == "CMH":
                        has_CMH = True
                        break
                if has_CMH:
                    break
            if has_CMH:
                break

        if not has_CMH:
            print(f"{pdb_id} does not actually contain CMH in structure, skipping.")
            with open(processed_file, "a") as pf:
                pf.write(f"{pdb_id},NO_CMH\n")
            return

        # =====================
        # 保存文件 & 序列
        # =====================
        folder = f"structures_with_CMH/{pdb_id}"
        os.makedirs(folder, exist_ok=True)
        for suffix, content in downloaded_files:
            with open(f"{folder}/{pdb_id}{suffix}", "w") as f:
                f.write(content)

        standard_aa = {"ALA","ARG","ASN","ASP","CYS","GLU","GLN","GLY","HIS",
                       "ILE","LEU","LYS","MET","PHE","PRO","SER","THR","TRP","TYR","VAL"}
        all_seq3 = []
        CMH_positions = []

        for model in structure:
            for chain in model:
                for residue in chain:
                    if not is_aa(residue, standard=False):
                        continue
                    resname = residue.resname.strip()
                    all_seq3.append(resname)
                    if resname == "CMH":
                        CMH_positions.append(len(all_seq3))

        try:
            seq1_str = "".join([seq1(resname.title(), custom_map={"MSE":"M"}) for resname in all_seq3])
        except Exception:
            seq1_str = "".join("X" for _ in all_seq3)

        with open(f"{folder}/{pdb_id}_sequence.fasta", "w") as f:
            f.write(f">{pdb_id}\n{seq1_str}\n")
        with open(f"{folder}/{pdb_id}_CMH_positions.txt", "w") as f:
            f.write(" ".join(map(str, CMH_positions)) + "\n")

        summary_rows.append([pdb_id, len(all_seq3), len(CMH_positions)])
        with open(processed_file, "a") as pf:
            pf.write(f"{pdb_id},YES\n")

        if time.time() - summary_last_write > 30:
            with open(summary_csv, "w", newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(["PDB_ID", "Sequence_Length", "CMH_Count"])
                writer.writerows(summary_rows)
            summary_last_write = time.time()
            print("Auto-saved summary.")

async def main():
    sem = asyncio.Semaphore(20)
    timeout = aiohttp.ClientTimeout(total=10)
    connector = aiohttp.TCPConnector(limit=20)
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        tasks = [fetch_and_process(session, pdb_id, sem) for pdb_id in pdb_ids]
        try:
            for f in tqdm(asyncio.as_completed(tasks), total=len(tasks), desc="Processing PDB IDs"):
                await f
        except asyncio.CancelledError:
            print("Cancelled by user or system, saving state.")

    with open(summary_csv, "w", newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["PDB_ID", "Sequence_Length", "CMH_Count"])
        writer.writerows(summary_rows)
    print(f"Done. Results saved to {summary_csv}")

if __name__ == "__main__":
    asyncio.run(main())
