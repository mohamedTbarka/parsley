#!/usr/bin/env python3
"""
Turbine Benchmark Suite

Measures:
- Task submission rate
- Task processing throughput
- End-to-end latency (p50, p95, p99)
- Memory usage
- Worker efficiency
"""

import time
import statistics
import psutil
import os
from typing import List, Dict, Any
from turbine import Turbine, task

# Initialize
app = Turbine(server="localhost:50051")


@task(queue="benchmark", store_result=False)
def noop_task():
    """No-op task for pure overhead measurement."""
    pass


@task(queue="benchmark", store_result=False)
def cpu_task(n: int = 1000):
    """CPU-bound task."""
    result = 0
    for i in range(n):
        result += i * i
    return result


@task(queue="benchmark", store_result=False)
def io_task(duration_ms: int = 100):
    """I/O-bound task (simulated with sleep)."""
    time.sleep(duration_ms / 1000.0)


def benchmark_submission_rate(num_tasks: int = 10000) -> Dict[str, Any]:
    """Measure task submission rate."""
    print(f"\n{'='*60}")
    print(f"Benchmark 1: Task Submission Rate ({num_tasks:,} tasks)")
    print('='*60)

    start = time.time()

    task_ids = []
    for i in range(num_tasks):
        result = noop_task.delay()
        task_ids.append(result.task_id)

    submit_time = time.time() - start

    rate = num_tasks / submit_time

    print(f"  Total time: {submit_time:.2f}s")
    print(f"  Submission rate: {rate:,.0f} tasks/sec")
    print(f"  Avg per task: {submit_time/num_tasks*1000:.2f}ms")

    return {
        "test": "submission_rate",
        "num_tasks": num_tasks,
        "total_time": submit_time,
        "rate": rate,
    }


def benchmark_throughput(num_tasks: int = 1000, task_type: str = "noop") -> Dict[str, Any]:
    """Measure end-to-end throughput."""
    print(f"\n{'='*60}")
    print(f"Benchmark 2: Throughput ({num_tasks:,} {task_type} tasks)")
    print('='*60)

    # Choose task
    if task_type == "noop":
        benchmark_task = noop_task
    elif task_type == "cpu":
        benchmark_task = cpu_task
    else:
        benchmark_task = io_task

    start = time.time()

    # Submit tasks
    results = []
    for i in range(num_tasks):
        result = benchmark_task.delay()
        results.append(result)

    submit_time = time.time() - start

    # Wait for completion
    completed = 0
    for result in results:
        try:
            result.get(timeout=60)
            completed += 1
        except:
            pass

    total_time = time.time() - start

    throughput = num_tasks / total_time

    print(f"  Submission: {submit_time:.2f}s ({num_tasks/submit_time:.0f} tasks/sec)")
    print(f"  Total time: {total_time:.2f}s")
    print(f"  Completed: {completed}/{num_tasks}")
    print(f"  Throughput: {throughput:,.0f} tasks/sec")

    return {
        "test": "throughput",
        "task_type": task_type,
        "num_tasks": num_tasks,
        "completed": completed,
        "total_time": total_time,
        "throughput": throughput,
    }


def benchmark_latency(num_samples: int = 100) -> Dict[str, Any]:
    """Measure end-to-end latency."""
    print(f"\n{'='*60}")
    print(f"Benchmark 3: Latency ({num_samples} samples)")
    print('='*60)

    latencies = []

    for i in range(num_samples):
        start = time.time()

        result = noop_task.delay()
        result.get(timeout=10)

        latency = (time.time() - start) * 1000  # Convert to ms
        latencies.append(latency)

    # Calculate percentiles
    sorted_latencies = sorted(latencies)

    p50 = statistics.median(sorted_latencies)
    p95 = sorted_latencies[int(len(sorted_latencies) * 0.95)]
    p99 = sorted_latencies[int(len(sorted_latencies) * 0.99)]
    avg = statistics.mean(sorted_latencies)
    min_lat = min(sorted_latencies)
    max_lat = max(sorted_latencies)

    print(f"  Min:  {min_lat:.1f}ms")
    print(f"  Avg:  {avg:.1f}ms")
    print(f"  p50:  {p50:.1f}ms")
    print(f"  p95:  {p95:.1f}ms")
    print(f"  p99:  {p99:.1f}ms")
    print(f"  Max:  {max_lat:.1f}ms")

    return {
        "test": "latency",
        "num_samples": num_samples,
        "min": min_lat,
        "avg": avg,
        "p50": p50,
        "p95": p95,
        "p99": p99,
        "max": max_lat,
    }


def benchmark_memory_usage() -> Dict[str, Any]:
    """Measure worker memory usage."""
    print(f"\n{'='*60}")
    print("Benchmark 4: Memory Usage")
    print('='*60)

    # Get current process memory
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()

    rss_mb = mem_info.rss / 1024 / 1024
    vms_mb = mem_info.vms / 1024 / 1024

    print(f"  Process RSS: {rss_mb:.1f} MB")
    print(f"  Process VMS: {vms_mb:.1f} MB")

    # Try to get worker processes (if accessible)
    worker_procs = []
    for proc in psutil.process_iter(['name', 'memory_info']):
        try:
            if 'turbine' in proc.info['name'].lower() or 'worker' in proc.info['name'].lower():
                worker_procs.append(proc)
        except:
            pass

    if worker_procs:
        total_worker_mem = sum(p.memory_info().rss for p in worker_procs) / 1024 / 1024
        print(f"  Total workers: {len(worker_procs)}")
        print(f"  Total worker memory: {total_worker_mem:.1f} MB")
        print(f"  Avg per worker: {total_worker_mem/len(worker_procs):.1f} MB")
    else:
        print("  (Worker memory not accessible from this process)")

    return {
        "test": "memory_usage",
        "client_rss_mb": rss_mb,
        "client_vms_mb": vms_mb,
    }


def benchmark_batch_processing(num_items: int = 1000, batch_size: int = 100) -> Dict[str, Any]:
    """Measure batch processing performance."""
    print(f"\n{'='*60}")
    print(f"Benchmark 5: Batch Processing ({num_items:,} items, batch_size={batch_size})")
    print('='*60)

    from turbine.batch import batch_map

    items = list(range(num_items))

    start = time.time()

    results = batch_map(noop_task, items, batch_size=batch_size)

    submit_time = time.time() - start

    # Wait for completion
    completed = 0
    for result in results:
        try:
            result.get(timeout=60)
            completed += 1
        except:
            pass

    total_time = time.time() - start

    print(f"  Submission: {submit_time:.2f}s")
    print(f"  Total time: {total_time:.2f}s")
    print(f"  Completed: {completed}/{num_items}")
    print(f"  Throughput: {num_items/total_time:,.0f} items/sec")
    print(f"  Efficiency: {num_items/len(results):.1f}x (batching advantage)")

    return {
        "test": "batch_processing",
        "num_items": num_items,
        "batch_size": batch_size,
        "num_batches": len(results),
        "total_time": total_time,
        "throughput": num_items / total_time,
    }


def run_all_benchmarks():
    """Run complete benchmark suite."""
    print_header()

    results = []

    try:
        # 1. Submission rate
        results.append(benchmark_submission_rate(10000))

        # 2. Throughput - noop
        results.append(benchmark_throughput(1000, "noop"))

        # 3. Latency
        results.append(benchmark_latency(100))

        # 4. Memory
        results.append(benchmark_memory_usage())

        # 5. Batch processing
        results.append(benchmark_batch_processing(1000, 100))

        # Summary
        print(f"\n{'='*60}")
        print("BENCHMARK SUMMARY")
        print('='*60)

        for result in results:
            print(f"\n{result['test']}:")
            for key, value in result.items():
                if key != 'test':
                    if isinstance(value, float):
                        print(f"  {key}: {value:.2f}")
                    else:
                        print(f"  {key}: {value}")

        print()
        print_success("All benchmarks completed!")

    except KeyboardInterrupt:
        print("\n\nBenchmarks interrupted by user")
    except Exception as e:
        print_error(f"Benchmark failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "submission":
            benchmark_submission_rate()
        elif sys.argv[1] == "throughput":
            benchmark_throughput()
        elif sys.argv[1] == "latency":
            benchmark_latency()
        elif sys.argv[1] == "memory":
            benchmark_memory_usage()
        elif sys.argv[1] == "batch":
            benchmark_batch_processing()
        else:
            print("Unknown benchmark. Available: submission, throughput, latency, memory, batch, all")
            sys.exit(1)
    else:
        run_all_benchmarks()
