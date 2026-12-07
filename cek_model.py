from ultralytics import YOLO
m = YOLO("models/best.pt")
print(m.task)
print(m.names)