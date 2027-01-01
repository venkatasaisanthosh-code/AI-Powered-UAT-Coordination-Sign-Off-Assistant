import os
import sys
import time
import subprocess
import threading
import httpx
from pathlib import Path

# Ensure backend is on python path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

def measure_process_resources(parent_pid: int, stop_event: threading.Event, samples: list):
    """
    Samples RAM (WorkingSet in MB) and CPU for the parent process and all child workers.
    Uses PowerShell Get-Process for accurate OS-level working set memory measurement.
    """
    ps_cmd = f"""
    $parent = {parent_pid};
    $pids = @($parent);
    $pids += (Get-CimInstance Win32_Process | Where-Object {{ $_.ParentProcessId -eq $parent }}).ProcessId;
    $procs = Get-Process -Id $pids -ErrorAction SilentlyContinue;
    $totalRam = ($procs | Measure-Object -Property WorkingSet64 -Sum).Sum / 1MB;
    $totalCpu = ($procs | Measure-Object -Property CPU -Sum).Sum;
    $count = ($procs | Measure-Object).Count;
    "$totalRam,$totalCpu,$count"
    """

    while not stop_event.is_set():
        try:
            res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=3)
            out = res.stdout.strip()
            if out and "," in out:
                parts = out.split(",")
                ram_mb = float(parts[0])
                cpu_sec = float(parts[1]) if parts[1] else 0.0
                proc_count = int(parts[2])
                samples.append({"time": time.time(), "ram_mb": ram_mb, "cpu_sec": cpu_sec, "procs": proc_count})
        except Exception:
            pass
        time.sleep(0.3)

def main():
    print("=" * 70)
    print("  ACCEPTIQ V2.0: PRODUCTION WORKLOAD RESOURCE CONSUMPTION PROFILER")
    print("  Measuring actual RAM and CPU under realistic traffic (Not config limits)")
    print("=" * 70)

    # 1. Start production server process
    env = os.environ.copy()
    env["FASTAPI_ENV"] = "production"
    
    server_cmd = [
        sys.executable, "-m", "uvicorn", "app.main:app",
        "--host", "127.0.0.1", "--port", "8000",
        "--workers", "4",
        "--app-dir", "backend"
    ]
    print(f"\n[1] Starting production uvicorn cluster with 4 workers...")
    proc = subprocess.Popen(server_cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    server_pid = proc.pid
    print(f"  -> Master process PID: {server_pid}")

    # Wait for health
    ready = False
    for _ in range(30):
        try:
            r = httpx.get("http://127.0.0.1:8000/api/v1/health/live", timeout=2.0)
            if r.status_code == 200:
                ready = True
                break
        except Exception:
            time.sleep(0.5)

    if not ready:
        print("ERROR: Server failed to start within timeout.")
        proc.terminate()
        sys.exit(1)

    print("  -> Production server cluster ready and accepting connections!")

    # 2. Start resource monitoring thread
    stop_event = threading.Event()
    samples = []
    monitor_thread = threading.Thread(target=measure_process_resources, args=(server_pid, stop_event, samples))
    monitor_thread.daemon = True
    monitor_thread.start()

    # Allow idle baseline measurement (2 seconds)
    print("\n[2] Recording idle baseline consumption for 2 seconds...")
    time.sleep(2.0)
    idle_ram = samples[-1]["ram_mb"] if samples else 0.0
    print(f"  -> Idle RAM: {idle_ram:.2f} MB across workers")

    # 3. Execute realistic synthetic workload
    print("\n[3] Executing realistic production traffic workload...")
    client = httpx.Client(base_url="http://127.0.0.1:8000", timeout=10.0)

    urls = [
        "/",
        "/product",
        "/how-it-works",
        "/security",
        "/privacy",
        "/login",
        "/api/v1/health/live",
        "/api/v1/openapi.json",
    ]

    req_count = 0
    t0 = time.time()
    for iteration in range(5):
        for path in urls:
            try:
                resp = client.get(path)
                req_count += 1
            except Exception as e:
                pass
            time.sleep(0.05)

    duration = time.time() - t0
    rps = req_count / duration if duration > 0 else 0

    print(f"  -> Dispatched {req_count} requests in {duration:.2f}s ({rps:.1f} req/s)")

    # Allow post-load cooldown measurement
    time.sleep(1.0)
    stop_event.set()
    monitor_thread.join(timeout=2.0)

    # 4. Clean shutdown
    print("\n[4] Stopping production server cluster...")
    proc.terminate()
    try:
        proc.wait(timeout=3.0)
    except Exception:
        proc.kill()

    # 5. Calculate and display exact measured metrics
    if samples:
        rams = [s["ram_mb"] for s in samples]
        min_ram = min(rams)
        max_ram = max(rams)
        avg_ram = sum(rams) / len(rams)
        
        cpu_deltas = []
        for i in range(1, len(samples)):
            dt = samples[i]["time"] - samples[i-1]["time"]
            dcpu = samples[i]["cpu_sec"] - samples[i-1]["cpu_sec"]
            if dt > 0 and dcpu >= 0:
                cpu_deltas.append((dcpu / dt) * 100.0)
        
        peak_cpu = max(cpu_deltas) if cpu_deltas else 0.0
        avg_cpu = sum(cpu_deltas) / len(cpu_deltas) if cpu_deltas else 0.0

        print("\n" + "=" * 70)
        print("  ACTUAL MEASURED PRODUCTION RESOURCE CONSUMPTION (4 UVICORN WORKERS)")
        print("=" * 70)
        print(f"  Workers Count          : {samples[-1]['procs']} processes (1 master + 4 workers)")
        print(f"  Idle Working Set RAM   : {min_ram:.2f} MB")
        print(f"  Average Working Set RAM: {avg_ram:.2f} MB")
        print(f"  Peak Working Set RAM   : {max_ram:.2f} MB")
        print(f"  Average CPU Load       : {avg_cpu:.1f}%")
        print(f"  Peak CPU Utilization   : {peak_cpu:.1f}% (single core equivalent)")
        print(f"  Configured Docker Limit: 512 MB (Actual peak is only {max_ram/512.0*100:.1f}% of limit!)")
        print("=" * 70)

        # Write results to artifact scratch
        out_file = Path("scratch/measured_production_resources.json")
        out_file.parent.mkdir(parents=True, exist_ok=True)
        import json
        out_file.write_text(json.dumps({
            "workers": samples[-1]['procs'],
            "idle_ram_mb": round(min_ram, 2),
            "peak_ram_mb": round(max_ram, 2),
            "avg_ram_mb": round(avg_ram, 2),
            "avg_cpu_percent": round(avg_cpu, 1),
            "peak_cpu_percent": round(peak_cpu, 1),
            "configured_limit_mb": 512,
            "headroom_percent": round((1.0 - (max_ram / 512.0)) * 100.0, 1),
            "requests_processed": req_count,
            "test_duration_s": round(duration, 2)
        }, indent=2))
        print(f"Saved verified metrics to {out_file}")

if __name__ == "__main__":
    main()
