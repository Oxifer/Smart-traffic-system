from ultralytics import YOLO
import cv2
import numpy as np

def detect_traffic(video_path, num_lanes=2):
    model = YOLO('yolov8n.pt')
    cap = cv2.VideoCapture(video_path)
    
    print(f"Opened video: {video_path} (frames={int(cap.get(cv2.CAP_PROP_FRAME_COUNT))}, fps={cap.get(cv2.CAP_PROP_FPS)})")
    
    max_vehicle_count = 0
    lane_counts = {1: 0, 2: 0}  # Set to 2 lanes as per your request
    congestion_detected = False
    accident_detected = False
    frame_count = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        if frame_count % 30 == 0:  # Har 1 sec pe check
            results = model(frame)
            
            # Get bounding boxes
            boxes = results[0].boxes.xyxy.cpu().numpy() if results[0].boxes is not None else np.array([])
            
            # Divide frame into 2 lanes (horizontal division)
            height, width = frame.shape[:2]
            lane_height = height // num_lanes
            current_lane_counts = [0] * num_lanes
            
            for box in boxes:
                x1, y1, x2, y2 = box
                center_y = (y1 + y2) / 2
                lane = int(center_y // lane_height) + 1  # Lane 1 or 2
                if 1 <= lane <= num_lanes and int(results[0].boxes.cls[boxes.tolist().index(box.tolist())]) in [2, 3, 5, 7]:
                    current_lane_counts[lane-1] += 1
            
            # Update max counts
            for i in range(num_lanes):
                lane_counts[i+1] = max(lane_counts[i+1], current_lane_counts[i])
            
            total_vehicles = sum(current_lane_counts)
            if total_vehicles > max_vehicle_count:
                max_vehicle_count = total_vehicles
            
            if max_vehicle_count > 15:  # Threshold for congestion
                congestion_detected = True
            
            # Accident check
            accident_detected = check_accident(boxes)
            
            print(f"Frame {frame_count}: detected {total_vehicles} vehicle(s)")
            
            # Optional: Show frame (comment for speed in dashboard)
            # annotated_frame = results[0].plot()
            # cv2.imshow('Detection', annotated_frame)
            # if cv2.waitKey(1) & 0xFF == ord('q'):
            #     break
    
    cap.release()
    # cv2.destroyAllWindows()
    
    return congestion_detected, accident_detected, max_vehicle_count, lane_counts

def check_accident(boxes):
    # Simple overlap check
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            box1 = boxes[i]
            box2 = boxes[j]
            if boxes_overlap(box1, box2):
                return True
    return False

def boxes_overlap(box1, box2):
    x1, y1, x2, y2 = box1
    x3, y3, x4, y4 = box2
    return (x1 < x4 and x2 > x3 and y1 < y4 and y2 > y3)

# Test (uncomment to run standalone)
# if __name__ == "__main__":
#     detect_traffic("video01.mp4", num_lanes=2)