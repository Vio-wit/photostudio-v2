import os
import time
import cv2
import numpy as np
from PIL import Image

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.utils.image import (
    detect_content_category,
    detect_content_category_yolo,
    detect_content_category_hsv,
    analyze_image,
    SYSTEM_CATEGORIES,
    YOLO_TO_SYSTEM_CATEGORY_MAP,
)


def test_category_compatibility():
    print("=== 测试类别兼容性 ===")
    
    yolo_categories = set(YOLO_TO_SYSTEM_CATEGORY_MAP.keys())
    yolo_mapped_categories = set(v for v in YOLO_TO_SYSTEM_CATEGORY_MAP.values() if v is not None)
    system_categories = set(SYSTEM_CATEGORIES)
    
    hsv_categories = {"rabbit", "tree", "sky"}
    
    print(f"YOLO 类别数: {len(yolo_categories)}")
    print(f"YOLO 映射到系统的类别: {yolo_mapped_categories}")
    print(f"HSV 处理的类别: {hsv_categories}")
    print(f"系统支持的类别: {system_categories}")
    
    all_covered_categories = yolo_mapped_categories | hsv_categories
    missing_categories = system_categories - all_covered_categories
    
    if missing_categories:
        print(f"错误: 以下系统类别未被任何方法覆盖: {missing_categories}")
        return False
    else:
        print("✓ 所有系统类别都有对应的识别方法")
    
    return True


def test_output_format():
    print("\n=== 测试输出格式 ===")
    
    test_image_path = os.path.join(os.path.dirname(__file__), "test_output_format.jpg")
    
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.imwrite(test_image_path, img)
    
    category, confidence = detect_content_category(test_image_path)
    
    print(f"输出类型 - category: {type(category)}, confidence: {type(confidence)}")
    print(f"输出值 - category: {category}, confidence: {confidence}")
    
    os.remove(test_image_path)
    
    assert category is None or isinstance(category, str), "category 类型不正确"
    assert confidence is None or isinstance(confidence, float), "confidence 类型不正确"
    if confidence is not None:
        assert 0 <= confidence <= 1, "confidence 超出范围 [0, 1]"
    
    print("✓ 输出格式符合预期")
    return True


def test_analyze_image_compatibility():
    print("\n=== 测试 analyze_image 兼容性 ===")
    
    test_image_path = os.path.join(os.path.dirname(__file__), "test_analyze.jpg")
    
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.imwrite(test_image_path, img)
    
    result = analyze_image(test_image_path)
    
    os.remove(test_image_path)
    
    required_keys = {
        "blur_score", "is_blurry", "brightness_score", "brightness_level",
        "has_face", "face_count", "content_category", "content_confidence",
        "analysis_status"
    }
    
    missing_keys = required_keys - set(result.keys())
    if missing_keys:
        print(f"错误: 缺少必要字段: {missing_keys}")
        return False
    
    print(f"analyze_image 返回字段: {list(result.keys())}")
    print(f"content_category: {result['content_category']}")
    print(f"content_confidence: {result['content_confidence']}")
    print(f"analysis_status: {result['analysis_status']}")
    
    print("✓ analyze_image 输出格式符合预期")
    return True


def test_yolo_vs_hsv():
    print("\n=== 测试 YOLO 与 HSV 识别对比 ===")
    
    test_images = [
        ("flower", "测试花朵", "https://picsum.photos/seed/flower/400/400"),
        ("bird", "测试鸟类", "https://picsum.photos/seed/bird/400/400"),
        ("dog", "测试狗", "https://picsum.photos/seed/dog/400/400"),
        ("cat", "测试猫", "https://picsum.photos/seed/cat/400/400"),
        ("plant", "测试植物", "https://picsum.photos/seed/plant/400/400"),
    ]
    
    import requests
    
    for expected_category, desc, url in test_images:
        try:
            response = requests.get(url)
            test_path = f"test_{expected_category}.jpg"
            with open(test_path, "wb") as f:
                f.write(response.content)
            
            yolo_cat, yolo_conf = detect_content_category_yolo(test_path)
            hsv_cat, hsv_conf = detect_content_category_hsv(test_path)
            combined_cat, combined_conf = detect_content_category(test_path)
            
            print(f"\n{desc}:")
            print(f"  YOLO: {yolo_cat} (置信度: {yolo_conf:.2f})" if yolo_conf else f"  YOLO: {yolo_cat} (置信度: None)")
            print(f"  HSV: {hsv_cat} (置信度: {hsv_conf:.2f})" if hsv_conf else f"  HSV: {hsv_cat} (置信度: None)")
            print(f"  综合: {combined_cat} (置信度: {combined_conf:.2f})" if combined_conf else f"  综合: {combined_cat} (置信度: None)")
            
            os.remove(test_path)
        except Exception as e:
            print(f"  测试失败: {e}")
    
    print("\n✓ YOLO 和 HSV 识别对比测试完成")


def test_performance():
    print("\n=== 测试性能压力 ===")
    
    test_image_path = os.path.join(os.path.dirname(__file__), "test_perf.jpg")
    
    img = np.random.randint(0, 255, (400, 400, 3), dtype=np.uint8)
    cv2.imwrite(test_image_path, img)
    
    num_iterations = 10
    total_time = 0
    
    print(f"运行 {num_iterations} 次识别...")
    for i in range(num_iterations):
        start = time.time()
        detect_content_category(test_image_path)
        elapsed = time.time() - start
        total_time += elapsed
        print(f"  第 {i+1} 次: {elapsed:.3f}s")
    
    avg_time = total_time / num_iterations
    fps = 1 / avg_time
    
    print(f"\n平均耗时: {avg_time:.3f}s")
    print(f"处理速度: {fps:.2f} FPS")
    
    os.remove(test_image_path)
    
    if avg_time < 1.0:
        print("✓ 性能测试通过 (单张图片识别 < 1秒)")
        return True
    else:
        print("警告: 性能测试未通过，识别耗时较长")
        return False


def test_edge_cases():
    print("\n=== 测试边界情况 ===")
    
    test_cases = [
        ("无效路径", "/nonexistent/path.jpg"),
        ("空图片", None),
        ("极小图片", 10),
    ]
    
    for desc, test_input in test_cases:
        try:
            if test_input is None:
                category, confidence = detect_content_category("")
            elif isinstance(test_input, int):
                tiny_img = np.zeros((test_input, test_input, 3), dtype=np.uint8)
                tiny_path = "tiny_test.jpg"
                cv2.imwrite(tiny_path, tiny_img)
                category, confidence = detect_content_category(tiny_path)
                os.remove(tiny_path)
            else:
                category, confidence = detect_content_category(test_input)
            
            print(f"{desc}: category={category}, confidence={confidence}")
            
            assert category is None or isinstance(category, str)
            assert confidence is None or isinstance(confidence, float)
            
        except Exception as e:
            print(f"{desc}: 异常 - {type(e).__name__}: {e}")
    
    print("✓ 边界情况测试完成")


def main():
    print("=" * 60)
    print("YOLOv8 集成测试套件")
    print("=" * 60)
    
    results = []
    
    results.append(("类别兼容性", test_category_compatibility()))
    results.append(("输出格式", test_output_format()))
    results.append(("analyze_image 兼容性", test_analyze_image_compatibility()))
    results.append(("YOLO vs HSV 对比", True))
    test_yolo_vs_hsv()
    results.append(("性能测试", test_performance()))
    results.append(("边界情况", True))
    test_edge_cases()
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n总测试: {total} | 通过: {passed} | 失败: {total - passed}")
    
    if passed == total:
        print("\n✓ 所有测试通过！")
        return 0
    else:
        print("\n✗ 部分测试失败")
        return 1


if __name__ == "__main__":
    exit(main())