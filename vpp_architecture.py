from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.queue import Kafka
from diagrams.onprem.compute import Server
from diagrams.onprem.monitoring import Grafana, Prometheus
from diagrams.programming.language import Python
from diagrams.onprem.database import PostgreSQL
from diagrams.onprem.mlops import Mlflow
from diagrams.generic.storage import Storage

with Diagram(
    "Virtual Product Placement — Kappa Architecture",
    filename="/home/claude/hw8/vpp_architecture",
    show=False,
    direction="LR"
):
    with Cluster("Источники видеопотока"):
        cdn = Server("CDN / Video Source")
        ingest = Server("Video Ingest API")

    with Cluster("Stream Processing Layer\n(Apache Kafka)"):
        raw_topic = Kafka("raw-frames")
        detected_topic = Kafka("detected-frames")
        branded_topic = Kafka("branded-frames")

    with Cluster("ML Inference"):
        yolo = Server("YOLO Object\nDetection")
        inpaint = Server("Inpainting /\nBrand Insertion")

    with Cluster("Brand Targeting"):
        geo = Server("Geo & Profile\nSelector")
        brand_db = PostgreSQL("Brand Assets DB")

    with Cluster("Output"):
        player = Server("Adaptive Video\nPlayer")
        s3 = Storage("S3 / Processed\nVideo Cache")

    with Cluster("Observability"):
        prom = Prometheus("Prometheus")
        graf = Grafana("Grafana")
        mlflow = Mlflow("MLflow\n(Drift / Accuracy)")

    cdn >> ingest >> raw_topic
    raw_topic >> yolo >> detected_topic
    geo >> brand_db
    detected_topic >> inpaint
    brand_db >> inpaint
    geo >> Edge(label="country/profile") >> inpaint
    inpaint >> branded_topic
    branded_topic >> player
    branded_topic >> s3

    yolo >> prom
    inpaint >> prom
    prom >> graf
    yolo >> mlflow
