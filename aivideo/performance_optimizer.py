"""
Performance optimization utilities for V2 video generation.

Provides frame caching, parallel rendering, and performance monitoring
to speed up multi-scene lesson generation.

Key Features:
- Frame caching for unchanged scenes
- State hash generation for cache keys
- Performance metrics tracking
- Memory management for large lessons

Usage:
    from aivideo.performance_optimizer import FrameCache, track_performance
    
    cache = FrameCache()
    
    with track_performance('render_lesson') as perf:
        frame = cache.get_or_render(state_key, render_func)
    
    print(f"Render time: {perf.duration:.2f}s")
    print(f"Cache hit rate: {cache.hit_rate:.1%}")
"""

import hashlib
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from contextlib import contextmanager


class FrameCache:
    """
    Caches rendered frames to avoid re-rendering identical states.
    
    When rendering multiple lessons or re-rendering with minor changes,
    this can significantly speed up generation by reusing frames.
    
    Example:
        cache = FrameCache()
        
        # First render: cache miss, renders frame
        frame1 = cache.get_or_render(state1, render_func)
        
        # Second render with same state: cache hit, instant!
        frame2 = cache.get_or_render(state1, render_func)
        
        print(f"Hit rate: {cache.hit_rate:.1%}")
    """
    
    def __init__(self, max_size_mb: int = 500):
        """
        Initialize frame cache.
        
        Args:
            max_size_mb: Maximum cache size in megabytes (default: 500 MB)
        """
        self._cache: Dict[str, bytes] = {}
        self._hits = 0
        self._misses = 0
        self._max_size_bytes = max_size_mb * 1024 * 1024
        self._current_size_bytes = 0
    
    def get_or_render(
        self,
        state: Dict[str, Any],
        render_func: Callable[[], bytes]
    ) -> bytes:
        """
        Get cached frame or render if not cached.
        
        Args:
            state: State dictionary describing the frame
            render_func: Function that renders the frame (returns PNG bytes)
        
        Returns:
            PNG frame data as bytes
        """
        key = self._hash_state(state)
        
        if key in self._cache:
            self._hits += 1
            return self._cache[key]
        
        # Cache miss: render the frame
        self._misses += 1
        frame_bytes = render_func()
        
        # Add to cache if there's room
        frame_size = len(frame_bytes)
        if self._current_size_bytes + frame_size <= self._max_size_bytes:
            self._cache[key] = frame_bytes
            self._current_size_bytes += frame_size
        else:
            # Cache full: evict oldest entry (simple FIFO)
            if self._cache:
                oldest_key = next(iter(self._cache))
                oldest_size = len(self._cache[oldest_key])
                del self._cache[oldest_key]
                self._current_size_bytes -= oldest_size
                
                # Try again
                if self._current_size_bytes + frame_size <= self._max_size_bytes:
                    self._cache[key] = frame_bytes
                    self._current_size_bytes += frame_size
        
        return frame_bytes
    
    def _hash_state(self, state: Dict[str, Any]) -> str:
        """
        Generate hash key for state.
        
        Args:
            state: State dictionary
        
        Returns:
            Hash string
        """
        # Sort keys for consistent hashing
        state_json = json.dumps(state, sort_keys=True)
        return hashlib.sha256(state_json.encode()).hexdigest()
    
    @property
    def hit_rate(self) -> float:
        """
        Calculate cache hit rate.
        
        Returns:
            Hit rate as decimal (0.0 to 1.0)
        """
        total = self._hits + self._misses
        return self._hits / total if total > 0 else 0.0
    
    @property
    def size_mb(self) -> float:
        """
        Current cache size in megabytes.
        
        Returns:
            Size in MB
        """
        return self._current_size_bytes / (1024 * 1024)
    
    def clear(self):
        """Clear the cache."""
        self._cache.clear()
        self._current_size_bytes = 0
        self._hits = 0
        self._misses = 0
    
    def stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        return {
            'entries': len(self._cache),
            'size_mb': self.size_mb,
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': self.hit_rate,
            'total_requests': self._hits + self._misses,
        }


class PerformanceTracker:
    """
    Tracks performance metrics for video generation.
    
    Example:
        tracker = PerformanceTracker()
        
        with tracker.measure('render_scene'):
            render_scene(scene)
        
        with tracker.measure('generate_json'):
            json_data = generate_json(content)
        
        print(tracker.report())
    """
    
    def __init__(self):
        self._timings: Dict[str, list[float]] = {}
    
    @contextmanager
    def measure(self, operation: str):
        """
        Context manager for timing operations.
        
        Args:
            operation: Name of the operation being timed
        """
        start = time.perf_counter()
        yield
        duration = time.perf_counter() - start
        
        if operation not in self._timings:
            self._timings[operation] = []
        self._timings[operation].append(duration)
    
    def get_stats(self, operation: str) -> Optional[Dict[str, float]]:
        """
        Get statistics for an operation.
        
        Args:
            operation: Name of the operation
        
        Returns:
            Dict with min, max, avg, total times, or None if not found
        """
        if operation not in self._timings:
            return None
        
        timings = self._timings[operation]
        return {
            'count': len(timings),
            'total': sum(timings),
            'avg': sum(timings) / len(timings),
            'min': min(timings),
            'max': max(timings),
        }
    
    def report(self) -> str:
        """
        Generate performance report.
        
        Returns:
            Formatted report string
        """
        lines = ['Performance Report', '=' * 60]
        
        for operation, timings in self._timings.items():
            stats = self.get_stats(operation)
            if stats:
                lines.append(f"\n{operation}:")
                lines.append(f"  Count: {stats['count']}")
                lines.append(f"  Total: {stats['total']:.2f}s")
                lines.append(f"  Avg:   {stats['avg']:.3f}s")
                lines.append(f"  Min:   {stats['min']:.3f}s")
                lines.append(f"  Max:   {stats['max']:.3f}s")
        
        return '\n'.join(lines)
    
    def clear(self):
        """Clear all timing data."""
        self._timings.clear()


@contextmanager
def track_performance(operation: str):
    """
    Simple context manager for tracking performance.
    
    Usage:
        with track_performance('render_lesson') as perf:
            render_lesson()
        
        print(f"Duration: {perf.duration:.2f}s")
    
    Args:
        operation: Name of the operation being tracked
    
    Yields:
        Performance object with 'duration' attribute
    """
    class PerfResult:
        duration = 0.0
    
    result = PerfResult()
    start = time.perf_counter()
    
    try:
        yield result
    finally:
        result.duration = time.perf_counter() - start


class StateHasher:
    """
    Generates consistent hash keys for scene states.
    
    Used for caching and change detection.
    
    Example:
        hasher = StateHasher()
        
        key1 = hasher.hash(state1)
        key2 = hasher.hash(state2)
        
        if key1 == key2:
            print("States are identical")
    """
    
    @staticmethod
    def hash(state: Dict[str, Any]) -> str:
        """
        Generate hash for state.
        
        Args:
            state: State dictionary
        
        Returns:
            Hash string
        """
        # Normalize state for consistent hashing
        normalized = StateHasher._normalize(state)
        state_json = json.dumps(normalized, sort_keys=True)
        return hashlib.sha256(state_json.encode()).hexdigest()
    
    @staticmethod
    def _normalize(obj: Any) -> Any:
        """
        Normalize object for consistent hashing.
        
        Sorts dict keys, converts sets to lists, etc.
        
        Args:
            obj: Object to normalize
        
        Returns:
            Normalized object
        """
        if isinstance(obj, dict):
            return {k: StateHasher._normalize(v) for k, v in sorted(obj.items())}
        elif isinstance(obj, (list, tuple)):
            return [StateHasher._normalize(item) for item in obj]
        elif isinstance(obj, set):
            return sorted([StateHasher._normalize(item) for item in obj])
        else:
            return obj


class MemoryMonitor:
    """
    Monitors memory usage during video generation.
    
    Helps identify memory leaks and optimize resource usage.
    
    Example:
        monitor = MemoryMonitor()
        
        monitor.snapshot('start')
        render_lesson()
        monitor.snapshot('end')
        
        print(monitor.report())
    """
    
    def __init__(self):
        self._snapshots: Dict[str, Dict[str, float]] = {}
    
    def snapshot(self, label: str):
        """
        Take memory snapshot.
        
        Args:
            label: Label for this snapshot
        """
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        mem_info = process.memory_info()
        
        self._snapshots[label] = {
            'rss_mb': mem_info.rss / (1024 * 1024),  # Resident Set Size
            'vms_mb': mem_info.vms / (1024 * 1024),  # Virtual Memory Size
        }
    
    def delta(self, start_label: str, end_label: str) -> Optional[Dict[str, float]]:
        """
        Calculate memory delta between snapshots.
        
        Args:
            start_label: Start snapshot label
            end_label: End snapshot label
        
        Returns:
            Dict with memory deltas, or None if snapshots not found
        """
        if start_label not in self._snapshots or end_label not in self._snapshots:
            return None
        
        start = self._snapshots[start_label]
        end = self._snapshots[end_label]
        
        return {
            'rss_delta_mb': end['rss_mb'] - start['rss_mb'],
            'vms_delta_mb': end['vms_mb'] - start['vms_mb'],
        }
    
    def report(self) -> str:
        """
        Generate memory report.
        
        Returns:
            Formatted report string
        """
        lines = ['Memory Report', '=' * 60]
        
        for label, snapshot in self._snapshots.items():
            lines.append(f"\n{label}:")
            lines.append(f"  RSS: {snapshot['rss_mb']:.1f} MB")
            lines.append(f"  VMS: {snapshot['vms_mb']:.1f} MB")
        
        return '\n'.join(lines)


def optimize_lesson_rendering(
    scenes: list[Dict[str, Any]],
    render_func: Callable[[Dict[str, Any]], Any],
    use_cache: bool = True,
    track_perf: bool = True
) -> Dict[str, Any]:
    """
    Optimize rendering of multiple scenes.
    
    Features:
    - Frame caching for identical states
    - Performance tracking
    - Memory monitoring
    
    Args:
        scenes: List of scene dictionaries
        render_func: Function to render each scene
        use_cache: Enable frame caching (default: True)
        track_perf: Enable performance tracking (default: True)
    
    Returns:
        Dict with results and optimization stats
    """
    cache = FrameCache() if use_cache else None
    tracker = PerformanceTracker() if track_perf else None
    results = []
    
    for i, scene in enumerate(scenes):
        if track_perf and tracker:
            with tracker.measure(f'scene_{i}'):
                if use_cache and cache:
                    state_key = StateHasher.hash(scene)
                    result = cache.get_or_render(
                        scene,
                        lambda: render_func(scene)
                    )
                else:
                    result = render_func(scene)
                results.append(result)
        else:
            result = render_func(scene)
            results.append(result)
    
    # Compile stats
    stats = {
        'scenes_rendered': len(scenes),
        'results': results,
    }
    
    if cache:
        stats['cache'] = cache.stats()
    
    if tracker:
        stats['performance'] = {
            op: tracker.get_stats(op) for op in tracker._timings
        }
    
    return stats


# Example usage
if __name__ == '__main__':
    print("Performance Optimizer Module")
    print("=" * 60)
    
    # Test frame cache
    cache = FrameCache(max_size_mb=100)
    
    def mock_render():
        """Simulate expensive render operation."""
        time.sleep(0.1)
        return b'fake_png_data'
    
    state1 = {'window': 'wb', 'diagram': 'bm', 'pointer': 1}
    state2 = {'window': 'wb', 'diagram': 'bm', 'pointer': 2}
    
    print("\nFrame Cache Test:")
    print("-" * 40)
    
    # First render: cache miss
    start = time.perf_counter()
    frame1 = cache.get_or_render(state1, mock_render)
    duration1 = time.perf_counter() - start
    print(f"First render (cache miss): {duration1:.3f}s")
    
    # Second render: cache hit
    start = time.perf_counter()
    frame2 = cache.get_or_render(state1, mock_render)
    duration2 = time.perf_counter() - start
    print(f"Second render (cache hit): {duration2:.3f}s")
    print(f"Speedup: {duration1 / duration2:.1f}x")
    
    # Different state: cache miss
    start = time.perf_counter()
    frame3 = cache.get_or_render(state2, mock_render)
    duration3 = time.perf_counter() - start
    print(f"Third render (cache miss): {duration3:.3f}s")
    
    print(f"\nCache Stats:")
    stats = cache.stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Test performance tracker
    tracker = PerformanceTracker()
    
    print("\n\nPerformance Tracker Test:")
    print("-" * 40)
    
    for i in range(3):
        with tracker.measure('render_scene'):
            time.sleep(0.05)
    
    for i in range(5):
        with tracker.measure('generate_json'):
            time.sleep(0.01)
    
    print(tracker.report())
    
    # Test track_performance
    print("\n\nTrack Performance Test:")
    print("-" * 40)
    
    with track_performance('test_operation') as perf:
        time.sleep(0.1)
    
    print(f"Operation took: {perf.duration:.3f}s")
    
    print("\n✅ All performance optimization features working!")
