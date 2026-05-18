import cv2
import numpy as np
import os

def test_detection(image_path):
    print(f"\nTesting: {image_path}")
    
    img = cv2.imread(image_path)
    if img is None:
        print("  -> Image read failed")
        return
    
    print(f"  -> Image shape: {img.shape}")
    
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    
    saturation_mean = s.mean() / 255.0
    value_mean = v.mean() / 255.0
    
    print(f"  -> Saturation mean: {saturation_mean:.2f}")
    print(f"  -> Value mean: {value_mean:.2f}")
    
    hist_hue = cv2.calcHist([h], [0], None, [180], [0, 180])
    max_hue_bin = np.argmax(hist_hue)
    print(f"  -> Dominant hue bin: {max_hue_bin}")
    
    flower_ranges = [((0, 20), (150, 180)), ((30, 60),), ((100, 140),)]
    plant_ranges = [((35, 90),), ((90, 140),)]
    sky_ranges = [((80, 170),)]
    animal_ranges = [((0, 60),)]
    
    def count_in_range(hue_channel, ranges):
        count = 0
        for r in ranges:
            if len(r) == 2:
                lower, upper = r
                if lower < upper:
                    mask = cv2.inRange(hue_channel, lower, upper)
                else:
                    mask1 = cv2.inRange(hue_channel, lower, 180)
                    mask2 = cv2.inRange(hue_channel, 0, upper)
                    mask = cv2.bitwise_or(mask1, mask2)
                count += cv2.countNonZero(mask)
            else:
                lower, = r
                upper = lower + 30
                mask = cv2.inRange(hue_channel, lower, min(upper, 180))
                count += cv2.countNonZero(mask)
        return count
    
    flower_count = count_in_range(h, flower_ranges)
    plant_count = count_in_range(h, plant_ranges)
    sky_count = count_in_range(h, sky_ranges)
    animal_count = count_in_range(h, animal_ranges)
    
    total = h.size
    print(f"  -> Flower pixels: {flower_count} ({flower_count/total*100:.1f}%)")
    print(f"  -> Plant pixels: {plant_count} ({plant_count/total*100:.1f}%)")
    print(f"  -> Sky pixels: {sky_count} ({sky_count/total*100:.1f}%)")
    print(f"  -> Animal pixels: {animal_count} ({animal_count/total*100:.1f}%)")

if __name__ == "__main__":
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads", "photos", "project_1")
    
    for filename in os.listdir(uploads_dir):
        if filename.endswith(('.jpg', '.jpeg', '.png')) and not filename.startswith('.'):
            if '_thumb' not in filename:
                test_detection(os.path.join(uploads_dir, filename))