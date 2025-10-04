def suggest_signal_timings(lane_counts):
    # lane_counts is a dict like {1: 15, 2: 10} (lane: vehicle count)
    vehicle_counts = list(lane_counts.values())  # Extract values [15, 10]
    total_vehicles = sum(vehicle_counts)  # Sum of all vehicles
    if total_vehicles == 0:
        total_vehicles = 1  # Avoid division by zero
    
    # Proportional timings for each lane
    timings = [(count / total_vehicles) * 120 for count in vehicle_counts]
    timings = [max(10, t) for t in timings]  # Minimum 10 seconds per lane
    total_timings = sum(timings)
    timings = [(t / total_timings) * 120 for t in timings]  # Normalize to 120 sec
    
    # Map timings back to lane numbers
    return dict(zip(lane_counts.keys(), [round(t, 1) for t in timings]))

# Test
if __name__ == "__main__":
    print(suggest_signal_timings({1: 15, 2: 10}))  # Should output {1: 60.0, 2: 40.0} or similar