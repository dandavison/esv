worker-scene:
	pkill 'QuickTime Player' || true
	python -m manim -v WARNING -p -qm examples/temporal/worker_scene.py WorkerScene
