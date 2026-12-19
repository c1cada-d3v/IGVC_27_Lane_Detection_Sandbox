import numpy as np
import cv2 as cv

# Learning Resources:
# - Starting with: https://docs.opencv.org/5.0/py_tutorials/py_gui/py_video_display/py_video_display.html
# - Soni, Radhika. *Lane Detection Using Computer Vision and Machine Learning for Self-Driving Cars*.
#   Texas A&M University, 2022. [Undergraduate Research Scholars Thesis] (https://oaktrust.library.tamu.edu/server/api/core/bitstreams/c3a258f6-2d5f-4c83-b25b-3431aa8addf1/content).
# - BitSolaris. [How to Define a Region of Interest (ROI) and Why It Matters](https://medium.com/@bitsolaris/how-to-define-a-region-of-interest-roi-and-why-it-matters-30590f8b2bd0).
# - HoughLinesP return shape changed from (N, 1, 4) to (N, 4) in OpenCV 5.0 (https://github.com/opencv/opencv/issues/29637)

cap = cv.VideoCapture(0)
if not cap.isOpened():
    print("Cannot open camera")
    exit()
while True:
    ret, frame = cap.read()
    if not ret:
        print("Can't receive frame (stream end?). Exiting ...")
        break

    # --------------------------------Preprocessing-------------------------------------------

    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY) # Kept the tutorial's grayscale conversion since we are only detecting white

    blurred = cv.medianBlur(gray, 5) # Median blurring to reduce salt-and-pepper noise 

    ret3, thresh = cv.threshold(blurred, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU) # Otsu's thresholding -> B&W

    canny = cv.Canny(thresh, 100, 200) # Canny edge detection

    # -------------------------------------ROI------------------------------------------------
    # Region of interest here could really be a triangle or a trapezoid and reduces the visual search area for what we are identifying
    # This is just a draft shape and might change during testing:
    pts = np.array([[380, 200], [260, 200], [0, 470], [640, 470]], dtype=np.int32) # Adjustable polygon vertices, 0 x 0 top left & 640 x 480 bottom right
    
    mask = np.zeros(canny.shape[:2], dtype=np.uint8)
    cv.fillPoly(mask, [pts], 255)  # White polygon on black mask creates the "window"
    roi_bgr = cv.bitwise_and(canny, canny, mask=mask)

    #  Probabilistic Hough Line Transform:
    linesP = cv.HoughLinesP(roi_bgr, 1, np.pi / 180, 50, None, 50, 10)

    cdstP = cv.cvtColor(roi_bgr, cv.COLOR_GRAY2BGR) # Watching out for when these tools turn outputs into single-channel, need to convert back to BGR
    # Drawing the lines in color
    if linesP is not None:
        for x1, y1, x2, y2 in linesP.reshape(-1, 4):
            cv.line(cdstP, (x1, y1), (x2, y2), (0, 255, 0), 2) # Green

    # ----------------------------------------------------------------------------------------
    # Show results:
    cv.imshow("Detected Lines (green) - Probabilistic Line Transform", cdstP)
    # Force quit:
    if cv.waitKey(1) == ord('q'):
        break
