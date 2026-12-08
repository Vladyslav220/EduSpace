from patterns import EventBus,ProgressObserver,CertificateObserver
bus=EventBus()
bus.subscribe(ProgressObserver())
bus.subscribe(CertificateObserver())
