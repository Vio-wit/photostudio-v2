import cv2
import numpy as np
import os

def debug_detection(image_path):
    print(f"\n=== {os.path.basename(image_path)} ===")
    
    img = cv2.imread(image_path)
    if img is None:
        print("Image read failed")
        return
    
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    
    saturation_mean = s.mean() / 255.0
    value_mean = v.mean() / 255.0
    
    print(f"Saturation: {saturation_mean:.3f}")
    print(f"Value: {value_mean:.3f}")
    
    category_features = {
        "flower": {"hue_ranges": [((0, 20), (150, 180)), ((30, 60),), ((100, 140),)], "min_saturation": 0.3},
        "bird": {"hue_ranges": [((0, 30),), ((30, 60),), ((90, 140),)], "min_saturation": 0.2},
        "rabbit": {"hue_ranges": [((0, 15),), ((165, 180),)], "min_saturation": 0.1, "min_value": 0.7},
        "dog": {"hue_ranges": [((10, 50),), ((50, 70),)], "min_saturation": 0.15},
        "cat": {"hue_ranges": [((0, 40),), ((40, 70),)], "min_saturation": 0.15},
        "animal": {"hue_ranges": [((0, 60),)], "min_saturation": 0.1},
        "plant": {"hue_ranges": [((35, 90),), ((90, 140),)], "min_saturation": 0.25},
        "tree": {"hue_ranges": [((40, 100),)], "min_saturation": 0.2},
        "sky": {"hue_ranges": [((80, 170),)], "min_saturation": 0.3, "min_value": 0.5},
    }
    
    def count_hue_in_range(hue_channel, ranges):
        count = 0
        for r in ranges:
            if len(r) == 2:
                lower, upper = r
                if lower < upper:
                    mask = cv2.inRange(hue_channel, np.array(lower, dtype=np.uint8), np.array(upper, dtype=np.uint8))
                else:
                    mask1 = cv2.inRange(hue_channel, np.array(lower, dtype=np.uint8), np.array(180, dtype=np.uint8))
                    mask2 = cv2.inRange(hue_channel, np.array(0, dtype=np.uint8), np.array(upper, dtype=np.uint8))
                    mask = cv2.bitwise_or(mask1, mask2)
                count += cv2.countNonZero(mask)
            else:
                lower, = r
                upper = lower + 30
                mask = cv2.inRange(hue_channel, np.array(lower, dtype=np.uint8), np.array(min(upper, 180), dtype=np.uint8))
                count += cv2.countNonZero(mask)
        return count

    total_pixels = h.size
    print(f"Total pixels: {total_pixels}")
    print(f"Threshold (1%): {total_pixels * 0.01}")
    
    for category, features in category_features.items():
        count = count_hue_in_range(h, features["hue_ranges"])
        percentage = count / total_pixels * 100
        
        valid = True
        reason = ""
        if "min_saturation" in features and saturation_mean < features["min_saturation"]:
            valid = False
            reason = f"(saturation {saturation_mean:.2f} < {features['min_saturation']})"
        if "min_value" in features and value_mean < features["min_value"]:
            valid = False
            reason = f"(value {value_mean:.2f} < {features['min_value']})"
        
        print(f"{category}: {count} pixels ({percentage:.2f}%) - {'VALID' if valid else 'INVALID'} {reason}")

if __name__ == "__main__":
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads", "photos", "project_1")
    
    for filename in os.listdir(uploads_dir):
        if filename.endswith(('.jpg', '.jpeg', '.png')) and not filename.startswith('.') and '_thumb' not in filename:
            debug_detection(os.path.join(uploads_dir, filename))