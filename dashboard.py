import streamlit as st
import cv2
import os
import time
from detection import detect_traffic
from signals import suggest_signal_timings
from routes import suggest_alternate_route

st.set_page_config(page_title="Smart Traffic Dashboard", layout="wide")

st.title("🚦 Smart Traffic Management Dashboard (Dynamic Priority)")
st.write("Upload a traffic video. The system will analyze lanes, prioritize green light to the busiest lane, then simulate re-analysis in a loop.")

# Upload section
uploaded_file = st.file_uploader("Choose a video file", type=['mp4', 'avi'])

if uploaded_file is not None:
    # Save uploaded file
    video_path = f"temp_{uploaded_file.name}"
    with open(video_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    st.video(video_path)  # Show video
    
    # Assume number of lanes (user said 2, but code has 4 - adjust here)
    num_lanes = 2  # Change to match your video (e.g., 2 lanes)
    
    if st.button("Start Analysis & Simulation"):
        with st.spinner("Initial Analysis..."):
            congestion, accident, total_vehicles, lane_counts = detect_traffic(video_path, num_lanes=num_lanes)  # Pass num_lanes
        
        # Display initial results
        st.subheader("Initial Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Vehicles", total_vehicles)
            st.metric("Congestion Detected", "Yes" if congestion else "No")
            st.metric("Accident Detected", "Yes" if accident else "No")
        
        with col2:
            st.subheader("Lane Counts")
            lane_data = [{"Lane": f"Lane {lane}", "Cars": count} for lane, count in lane_counts.items()]
            st.dataframe(lane_data)
        
        if congestion or accident:
            # Start simulation loop
            st.subheader("Simulation Loop: Dynamic Green Light Priority")
            simulation_container = st.container()
            
            loop_count = 0
            while loop_count < 1000:  # Changed from 5 to 1000
                with simulation_container:
                    st.write(f"**Loop {loop_count + 1}**")
                    
                    # Suggest timings with priority to busiest lane
                    timings = suggest_signal_timings(lane_counts)
                    
                    # Find busiest lane
                    busiest_lane = max(lane_counts, key=lane_counts.get)
                    st.write(f"Busiest Lane: Lane {busiest_lane} with {lane_counts[busiest_lane]} cars - Giving green first!")
                    
                    # Show suggestions
                    signal_data = [{"Lane": f"Lane {lane}", "Green Time (sec)": time, "Priority": "First Green" if lane == busiest_lane else "Next"} for lane, time in timings.items()]
                    st.dataframe(signal_data)
                    
                    # Simulate "re-analysis" - fake update lane counts
                    import random
                    for lane in lane_counts:
                        lane_counts[lane] += random.randint(-3, 3)
                        lane_counts[lane] = max(0, lane_counts[lane])
                    
                    # Wait and rerun for "loop"
                    time.sleep(2)  # Simulate time delay
                    st.rerun()  # Updated from experimental_rerun
                
                loop_count += 1
            
            # After loops, generate route if needed
            if st.button("Generate Alternate Route"):
                suggest_alternate_route(congested=congestion)
                st.success("Route map saved! Check 'route_map.html'.")
                st.components.v1.html(open('route_map.html', 'r').read(), height=400)
        else:
            st.success("No issues! Normal traffic.")
        
        # Cleanup
        os.remove(video_path)

# Sidebar
with st.sidebar:
    st.write("**Simulation Info:**")
    st.write("- Analyzes lanes (set to 2 lanes)")
    st.write("- Prioritizes green to busiest lane")
    st.write("- Loops: Re-analyzes (simulated changes)")
    st.write("- Stops after 1000 loops (edit for more)")