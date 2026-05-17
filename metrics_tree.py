from diagrams import Diagram, Cluster, Edge
from diagrams.programming.language import Python
from diagrams.onprem.monitoring import Grafana, Prometheus
from diagrams.onprem.compute import Server

with Diagram("ML Service Metrics Tree", filename="/home/claude/hw8/metrics_tree", show=False, direction="TB"):
    with Cluster("Бизнес-метрики"):
        rev = Server("Выручка\n(Revenue per request)")
        conv = Server("Конверсия\n(CTR бренда)")
        avail = Server("Доступность\n(Availability > 99%)")

    with Cluster("Метрики приложения"):
        lat = Server("Latency p95 < 1s")
        err = Server("Error Rate < 1%")
        rps = Server("Throughput (RPS)")

    with Cluster("ML-метрики"):
        acc = Server("Detection Score\n(mAP > 0.7)")
        drift = Server("Data Drift\n(PSI, JS distance)")
        deg = Server("Model Degradation\n(accuracy over time)")

    with Cluster("Инфраструктурные метрики"):
        cpu = Server("CPU / GPU %")
        mem = Server("RAM / VRAM %")
        q = Server("Queue Depth\n(Redis lag)")

    prom = Prometheus("Prometheus")
    graf = Grafana("Grafana")

    lat >> Edge(color="red", label="SLO") >> graf
    err >> Edge(color="red") >> graf
    acc >> Edge(color="orange") >> graf
    drift >> Edge(color="orange") >> graf

    cpu >> prom
    mem >> prom
    q >> prom
    prom >> graf

    lat >> rev
    conv >> rev
    avail >> rev
