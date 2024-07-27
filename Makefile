worker-scene:
	pkill 'QuickTime Player' || true
	time python examples/temporal/worker_scene.py

worker-scene-profile:
	pkill 'QuickTime Player' || true
	time python -m cProfile -o prof.out examples/temporal/worker_scene.py
