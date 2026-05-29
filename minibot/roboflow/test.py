from inference import InferencePipeline
from inference.core.interfaces.camera.entities import VideoFrame
import threading
import cv2
import supervision as sv
import os
os.environ['ROBOFLOW_API_KEY'] = 'lv537aiONpkXqcKGhEMS'
from pySabertooth import Sabertooth

label_annotator = sv.LabelAnnotator()
box_annotator = sv.BoxAnnotator()

class VideoInferencer:
    def __init__(self):
        self.sabertooth = Sabertooth(port = '/dev/ttyS0', baudrate = 9600)
        self.prediction_list = []
        self.lock = threading.Lock()
        self.camera_thread = threading.Thread(target=self.start_background_thread)
        self.pipeline = None

    def start_inferencing(self):
        self.camera_thread.start()

    def start_background_thread(self):
        # Initialize the inference pipeline
        self.pipeline = InferencePipeline.init(
            model_id="rock-paper-scissors-sxsw/11",
            video_reference=("/dev/video1"),
            on_prediction=self.my_custom_sink,
        )
        self.pipeline.start()
        self.pipeline.join()

    def my_custom_sink(self, predictions: dict, video_frame: VideoFrame):
        labels = [p["class"] for p in predictions["predictions"]]
        detections = sv.Detections.from_inference(predictions)
        if not predictions["predictions"]:
            print("No objects detected")
        else:
            for pred in predictions["predictions"]:
                x, y = pred["x"], pred["y"]
                print(f"Detected object at x: {x}, y: {y}")
                
                if x < 300:
                    print("Move left")
                    self.sabertooth.drive(1,10)
                elif x > 400:
                    print("Move right")
                    self.sabertooth.drive(2,10)
                elif (x>300 & x < 400):
                    self.sabertooth.drive(1,10)
                    self.sabertooth.drive(2,10)                    
                else:
                    print("Rotate")
                    self.sabertooth.drive(2,10)
        image = label_annotator.annotate(
            scene=video_frame.image.copy(), detections=detections, labels=labels
        )
        image = box_annotator.annotate(image, detections=detections)
       # cv2.imshow("Predictions", image)
        cv2.waitKey(1)

        # Update the prediction list with thread-safe access
        with self.lock:
            self.prediction_list = predictions["predictions"]

    def stop_inferencing(self):
        if self.pipeline:
            self.pipeline.terminate()
        self.camera_thread.join()

    def get_latest_detections(self):
        with self.lock:
            return self.prediction_list


if __name__ == "__main__":
    inferencer = VideoInferencer()
    inferencer.start_inferencing()

    try:
        while True:
            detections = inferencer.get_latest_detections()
            for det in detections:
                x = det.get('x', 'N/A')  
                y = det.get('y', 'N/A')  
                print(f"Processing detected object at x: {x}, y: {y}")
            threading.Event().wait(2)
    except KeyboardInterrupt:
        inferencer.stop_inferencing()


